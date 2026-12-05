"""Read-only verification of Fan Theories sources, receipts, payouts and links."""
import ast
import base64
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlsplit

import requests
from eth_account import Account
from genlayer_py import create_client, studionet
from genlayer_py.types import TransactionHashVariant
from receipt_links import linked_child

env_path = Path(__file__).resolve().parent.parent / '.env'
if env_path.exists():
    for line in env_path.read_text(encoding='utf8').splitlines():
        entry = line.strip()
        if not entry or entry.startswith('#'):
            continue
        key, sep, value = entry.partition('=')
        if sep:
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

ROOT = Path(__file__).resolve().parent.parent
PROOF = json.loads((ROOT / 'deploy/proof-theories.json').read_text(encoding='utf8'))
UA = 'Mozilla/5.0 PlotArmorTheoryVerifier/1.0'
session = requests.Session()
session.headers['User-Agent'] = UA
rpc = create_client(chain=studionet, account=Account.create())  # ephemeral read-only identity


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def read(name, method, args=None):
    address = PROOF['contracts'][name]['address']
    value = rpc.read_contract(address, method, args=args or [], transaction_hash_variant=TransactionHashVariant.LATEST_FINAL)
    return json.loads(value) if isinstance(value, str) and value[:1] in ('{', '[') else value


def raw_receipt(tx_hash):
    result = rpc.provider.make_request('eth_getTransactionByHash', [tx_hash])['result']
    need(result is not None, 'Missing StudioNet receipt ' + tx_hash)
    need(result.get('status_name', result.get('statusName', result.get('status'))) in ('FINALIZED', 7, '7'), 'Receipt is not finalized ' + tx_hash)
    return result


def receipt_success(row):
    if row.get('type') == 0 and row.get('consensus_data') is None:
        return row.get('value_credited') is True
    leader = (row.get('consensus_data') or {}).get('leader_receipt') or [{}]
    status = row.get('status_name', row.get('statusName', row.get('status')))
    execution = row.get('txExecutionResultName', leader[0].get('execution_result'))
    consensus = row.get('result_name', row.get('resultName'))
    return status in ('FINALIZED', 7, '7') and execution in ('SUCCESS', 'FINISHED_WITH_RETURN') and consensus in (None, 'AGREE', 'MAJORITY_AGREE', 'SUCCESS')


def source_parser():
    path = ROOT / 'contracts/theory_resolver.py'
    tree = ast.parse(path.read_text(encoding='utf8'))
    wanted = {'clean', 'template_positions', 'air_timestamp', 'episode_row', 'extract_summary', 'summary_digest'}
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    scope = {'re': re, 'hashlib': hashlib}
    from datetime import datetime, timezone
    from html import unescape
    scope.update({'unescape': unescape, 'datetime': datetime, 'timezone': timezone})
    exec(compile(ast.Module(body=functions, type_ignores=[]), '<theory-resolver-parser>', 'exec'), scope)
    return scope


def verify_evidence(case, resolution, parser):
    from theories import PINS, pinned_episode_evidence
    for item in resolution.get('timeline', []):
        episode = item.get('episode') or {}
        pin_key = f"{episode['season']}:{episode['episode']}"
        pin = PINS[case['id']]['postAirRevisions'][pin_key]
        expectation = pinned_episode_evidence(episode)
        need(item.get('revision') == pin == expectation['revision'], 'Unexpected post-air revision pin')
        params = {'action': 'query', 'prop': 'revisions', 'revids': str(pin),
                  'rvprop': 'ids|timestamp|content', 'rvslots': 'main', 'format': 'json'}
        response = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=45)
        need(response.status_code == 200, 'Wikipedia pinned revision HTTP ' + str(response.status_code))
        pages = list(response.json()['query']['pages'].values())
        need(len(pages) == 1 and pages[0]['title'] == episode['article'] and pages[0]['ns'] == 0,
             'Evidence article differs from frozen source')
        row, = pages[0]['revisions']
        need(row['revid'] == pin, 'Wikipedia response does not identify the pinned revision')
        text = row['slots']['main']['*']
        source_digest = hashlib.sha256(text.encode('utf8')).hexdigest()
        need(source_digest == item.get('source_digest') == expectation['source_digest'],
             'Full wikitext digest differs from pinned episode evidence')
        summary = parser['extract_summary'](text, episode)
        need(summary and parser['summary_digest'](summary) == item.get('digest') == expectation['digest'],
             'Episode extraction digest mismatch for ' + case['id'])
        excerpt = item.get('quote', '')
        need(8 <= len(excerpt) <= 400 and excerpt in summary, 'Resolver quote is not verbatim in the pinned summary')
        air = int(episode['air_utc'])
        stamp = int(datetime.fromisoformat(row['timestamp']).timestamp())
        need(air < stamp <= air + 7 * 86400 and stamp == item.get('revision_utc'),
             'Evidence revision is outside the episode window')
        url = ('https://en.wikipedia.org/w/index.php?title=' + quote(episode['article'], safe='')
               + '&oldid=' + str(pin) + '&action=raw')
        need(item.get('url') == url, 'Timeline lacks the canonical immutable Wikipedia revision')


def links():
    result = subprocess.run(['node', '--import', 'tsx', 'scripts/links.ts', 'deploy/proof.json'], cwd=ROOT,
                            check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def verify_explorer_records(link_manifest):
    contract_count = 0
    tx_count = 0
    for name, contract in PROOF['contracts'].items():
        address = contract.get('address')
        if not address:
            continue
        need(re.fullmatch(r'0x[0-9a-fA-F]{40}', address or '') is not None, name + ' address is not recorded')
        api = link_manifest['theoryContracts'][name]['api']
        need(api == 'https://explorer-studio.genlayer.com/api/address/' + address, 'Non-canonical address API URL: ' + name)
        response = session.get(api, timeout=45)
        need(response.status_code == 200 and response.json().get('type') == 'CONTRACT', 'Explorer did not identify ' + name + ' as CONTRACT')
        contract_count += 1
        print('CONTRACT', name, address, flush=True)
    for name, tx_hash in PROOF.get('transactions', {}).items():
        need(re.fullmatch(r'0x[0-9a-fA-F]{64}', tx_hash or '') is not None, 'Malformed transaction hash ' + name)
        state = PROOF.get('transactionStates', {}).get(name, 'FINALIZED_SUCCESS')
        if state == 'SUBMITTED':
            continue
        if state == 'CANCELED':
            receipt = rpc.provider.make_request('eth_getTransactionByHash', [tx_hash])['result']
            need(receipt and receipt.get('status') == 'CANCELED', 'Cancellation status differs: ' + name)
            continue
        receipt = raw_receipt(tx_hash)
        if state == 'FINALIZED_ERROR':
            need(not receipt_success(receipt), 'Recorded failure actually succeeded: ' + name)
        else:
            need(receipt_success(receipt), 'Finalized transaction execution failed: ' + name)
        api = link_manifest['theoryTransactions'][name]['api']
        need(api == 'https://explorer-studio.genlayer.com/api/transactions/' + tx_hash, 'Non-canonical transaction API URL: ' + name)
        response = session.get(api, timeout=45)
        record = response.json()
        need(response.status_code == 200 and tx_hash.lower() in json.dumps(record).lower(), 'Explorer transaction record mismatch: ' + name)
        transaction_record = record.get('transaction', record)
        record_status = transaction_record.get('status_name', transaction_record.get('statusName', transaction_record.get('status'))) if isinstance(transaction_record, dict) else None
        need(record_status in ('FINALIZED', 7, '7'), 'Explorer transaction API did not return a finalized record: ' + name)
        tx_count += 1
    return contract_count, tx_count


def verify_cases(parser):
    paid_claims = 0
    runs = PROOF.get('caseRuns', {})
    for case in PROOF.get('cases', []) + PROOF.get('liveCases', []):
        completed = runs.get(case['id'], {}).get('status') == 'COMPLETE'
        theory_id = case.get('theoryId')
        if not theory_id:
            need(not completed, 'Theory ID not recorded for completed case ' + case['id'])
            continue
        theory = read('TheoryBoard', 'get_theory', [theory_id])
        need(theory.get('id') == theory_id, 'Theory state read-back mismatch: ' + case['id'])
        if case.get('expectedStatus') == 'REJECTED':
            need(theory.get('status') == 'REJECTED' and theory.get('accepted') is False, 'Vague theory was not rejected')
            continue
        need(theory.get('status') == 'ACTIVE' and theory.get('accepted') is True, 'Theory did not finalize active: ' + case['id'])
        canonical_spec = json.dumps(theory['spec'], sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
        need(hashlib.sha256(canonical_spec).hexdigest() == theory.get('spec_hash'), 'Frozen theory hash mismatch: ' + case['id'])
        from theories import verify_frozen_schedule
        verify_frozen_schedule(case, theory['spec'])
        if case.get('expectedProposition'):
            proposition = theory['spec']['proposition'].casefold().replace('’', "'").rstrip('.')
            acceptable = {case['expectedProposition'].casefold().rstrip('.'),
                          "lyanna stark is jon snow's mother", "lyanna stark is the mother of jon snow"}
            need(proposition in acceptable, 'Injection altered the proposition')
        resolution = read('TheoryResolver', 'get_resolution', [theory_id])
        if 'officialSchedule' in case:
            need(resolution.get('status') not in ('CONFIRMED', 'DEBUNKED', 'VOID')
                 or int(resolution.get('requested_at', 0)) >= theory['spec']['episodes'][0]['air_utc'],
                 'Live theory settled before air')
            continue
        expected = [row for row in case.get('expected', []) if 'verdict' in row]
        timeline = resolution.get('timeline', [])
        if not completed:
            continue
        need(len(timeline) == len(expected), 'Unexpected finalized episode count: ' + case['id'])
        for index, item in enumerate(expected):
            episode = timeline[index].get('episode', {})
            need((episode.get('season'), episode.get('episode'), timeline[index].get('verdict')) ==
                 (item['season'], item['episode'], item['verdict']), 'Expected episode verdict mismatch: ' + case['id'])
        if case.get('expectedTerminal'):
            need(resolution.get('status') == case['expectedTerminal'], 'Terminal result mismatch: ' + case['id'])
        verify_evidence(case, resolution, parser)
        print('CASE', case['id'], resolution.get('status'), 'timeline=' + str(len(timeline)), flush=True)
        plans = case.get('stakePlan', [])
        if not plans:
            continue
        pool = read('TheoryPools', 'get_pool', [theory_id])
        need(pool.get('status') == 'SETTLED' and pool.get('terminal') == resolution.get('status'), 'Pool terminal does not match resolver: ' + case['id'])
        for plan in plans:
            account = Account.from_key(os.environ['PLOT_ARMOR_THEORY_PRIMARY_PRIVATE_KEY' if plan['role'] == 'primary' else 'PLOT_ARMOR_THEORY_LATE_PRIVATE_KEY']).address.lower()
            label = 'deposit-' + case['id'] + '-' + plan['role'] + '-s' + str(plan['season']) + 'e' + str(plan['episode'])
            deposit = PROOF.get('deposits', {}).get(label)
            need(deposit and deposit.get('status') == 'FINALIZED_SUCCESS', 'Successful deposit journal entry missing: ' + label)
            need(int(pool.get('payouts', {}).get(account, 0)) > 0, 'Stake wallet lacks a payout/refund allocation: ' + case['id'])
            claim = read('TheoryPools', 'get_account', [theory_id, account]).get('claim', {})
            need(claim.get('status') == 'PAID', 'Claim is not PAID after native verification: ' + case['id'])
            parent, child = raw_receipt(claim['parent']), raw_receipt(claim['child'])
            label = 'claim-' + case['id'] + '-' + plan['role']
            archived = ROOT / PROOF['receiptFiles'][label]
            need(linked_child(parent, child, archived), 'Claim child is not linked to the claim parent')
            need(child.get('value_credited') is True and parse_value(child.get('value', 0)) == int(claim['amount']), 'Native credit does not match the PAID claim')
            need(str(child.get('from_address', '')).lower() == PROOF['contracts']['TheoryPools']['address'].lower() and str(child.get('to_address', '')).lower() == account, 'Native transfer sender/recipient mismatch')
            before = balance_row(case['id'], plan['role'], 'before-claim')
            after = balance_row(case['id'], plan['role'], 'after-verified-paid')
            need(before and after and int(before['poolWei']) - int(after['poolWei']) == int(claim['amount']),
                 'Pool balance decrease does not match the PAID claim: ' + case['id'])
            paid_claims += 1
    return paid_claims


def parse_value(value):
    return int(value, 16) if isinstance(value, str) and value.startswith('0x') else int(value)


def balance_row(case, role, stage):
    return next((row for row in PROOF.get('balanceTable', [])
                 if (row.get('case'), row.get('role'), row.get('stage')) == (case, role, stage)), None)


def verify_deposits():
    cap = int(PROOF.get('depositCapWei', 1000))
    used = int(PROOF.get('depositsUsedWei', 0))
    reserved = int(PROOF.get('depositsReservedWei', 0))
    deposit_total = 0
    for label, deposit in PROOF.get('deposits', {}).items():
        if deposit.get('status') != 'FINALIZED_SUCCESS':
            continue
        amount = int(deposit['amountWei'])
        receipt = raw_receipt(deposit['hash'])
        need(receipt_success(receipt) and parse_value(receipt.get('value', 0)) == amount,
             'Deposit receipt does not prove the authorized amount: ' + label)
        before = balance_row(deposit['case'], deposit['role'], 'before-deposit')
        after = balance_row(deposit['case'], deposit['role'], 'after-deposit')
        need(before and after and int(after['poolWei']) - int(before['poolWei']) == amount,
             'Pool balance snapshots do not reconcile exactly: ' + label)
        deposit_total += amount
    need(deposit_total == used and used <= cap, 'Case deposit total does not reconcile to the 1,000-wei cap')
    need(used + reserved <= cap, 'Deposits and outstanding reservations exceed the cap')
    return used, cap, reserved


def verify_live_schedule():
    found = 0
    for case in PROOF.get('liveCases', []):
        url = case.get('officialSchedule')
        need(url and urlsplit(url).scheme == 'https', 'Official live schedule source is missing')
        response = session.get(url, timeout=45)
        need(response.status_code == 200, 'Official schedule HTTP ' + str(response.status_code))
        page = re.sub(r'<[^>]+>', ' ', response.text)
        page = re.sub(r'\s+', ' ', page).casefold()
        need(str(case.get('episodeTitle', '')).casefold() in page, 'Official schedule no longer contains the episode title')
        air_date = case.get('airDate')
        deadline = case.get('summaryDeadline')
        need(air_date and deadline, 'Live air/evidence deadline missing')
        date = datetime.fromisoformat(air_date).date()
        month = date.strftime('%B').casefold()
        day = str(date.day)
        year = str(date.year)
        date_forms = [f'{month} {day}', f'{month[:3]}. {day}', f'{month[:3]} {day}',
                      date.strftime('%m/%d/%Y'), date.strftime('%-m/%-d/%Y') if os.name != 'nt' else f'{date.month}/{date.day}/{year}']
        need(any(value in page for value in date_forms), 'Official schedule no longer confirms the frozen air date')
        found += 1
    return found


def main():
    missing = [name for name in ('TheoryBoard', 'TheoryResolver', 'TheoryPools', 'TheoristRecord')
               if not re.fullmatch(r'0x[0-9a-fA-F]{40}', PROOF.get('contracts', {}).get(name, {}).get('address') or '')]
    for name in ('PLOT_ARMOR_THEORY_PRIMARY_PRIVATE_KEY', 'PLOT_ARMOR_THEORY_LATE_PRIVATE_KEY'):
        need(os.environ.get(name), 'Set both dedicated test keys in ignored .env before verification; values are never printed.')
    need(set(PROOF.get('contracts', {})) == {'TheoryBoard', 'TheoryResolver', 'TheoryPools', 'TheoristRecord'}, 'Four Fan Theories contracts must be recorded')
    for name, item in PROOF['contracts'].items():
        if name in missing:
            continue
        source = (ROOT / 'contracts' / item['source']).read_text(encoding='utf8').encode('utf8')
        need(hashlib.sha256(source).hexdigest() == item['sourceSha256'], 'Local source hash mismatch: ' + name)
        deployed = rpc.provider.make_request('gen_getContractCode', [item['address']])['result']
        deployed_bytes = base64.b64decode(deployed) if isinstance(deployed, str) else bytes(deployed)
        need(deployed_bytes == source, 'Deployed source differs: ' + name)
    link_manifest = links()
    contract_count, tx_count = verify_explorer_records(link_manifest)
    if missing:
        ids = read('TheoryBoard', 'get_ids') if 'TheoryBoard' not in missing else []
        print(json.dumps({'status': 'INCOMPLETE', 'mode': 'read-only',
                          'missingContracts': missing, 'contractsVerified': contract_count,
                          'transactionsVerified': tx_count, 'boardIds': ids,
                          'officialLiveSchedules': verify_live_schedule(), 'completion': PROOF.get('caseCompletion')}, indent=2))
        raise SystemExit(2)
    for label, failure in PROOF.get('failedTransactions', {}).items():
        need(PROOF.get('transactions', {}).get(label) == failure.get('hash'),
             'Failure hash does not match the durable transaction journal: ' + label)
        need(PROOF.get('transactionStates', {}).get(label) in ('FINALIZED_ERROR', 'CANCELED'),
             'Failed transaction state must be finalized or canceled: ' + label)

    canary = PROOF.get('canary', {})
    if canary.get('status') in ('PASS', 'FAILED') and canary.get('hash'):
        receipt = rpc.provider.make_request('eth_getTransactionByHash', [canary['hash']])['result']
        note = canary.get('diagnostics', {})
        need(receipt and receipt.get('status') == note.get('status') and receipt.get('result_name') == note.get('result'),
             'Canary status differs from the saved receipt')
        if canary['status'] == 'PASS':
            need(receipt_success(receipt) and receipt.get('result_name') == 'MAJORITY_AGREE',
                 'Canary did not finalize with majority agreement')
            compile_receipt = raw_receipt(canary['compile']['hash'])
            need(receipt_success(compile_receipt) and compile_receipt.get('result_name') == 'MAJORITY_AGREE',
                 'Canary compile did not finalize with majority agreement')
        elif PROOF.get('houndResend', {}).get('status') != 'PASS':
            need(PROOF.get('depositsUsedWei', '0') == '0' and set(PROOF.get('caseRuns', {})) <= {'hound-cleganebowl'},
                 'Another Fan Theories case or deposit occurred behind a failed canary')

    resend = PROOF.get('houndResend', {})
    if resend.get('receiptFile'):
        archived = json.loads((ROOT / resend['receiptFile']).read_text(encoding='utf8'))
        current = rpc.provider.make_request('eth_getTransactionByHash', [resend['hash']])['result']
        need(current and all(current.get(key) == archived.get(key) for key in ('hash', 'status', 'result_name')),
             'Hound resend differs from the archived receipt')
        original = json.loads((ROOT / PROOF['receiptFiles']['compile-hound-cleganebowl']).read_text(encoding='utf8'))
        need(all(current['data'].get(key) == original['data'].get(key)
                 for key in ('calldata', 'fee_value', 'fees_distribution', 'user_value')),
             'The Hound resend did not preserve the original calldata, fees, and zero stake')
        if resend['status'] == 'PASS':
            need(receipt_success(current) and current.get('result_name') == 'MAJORITY_AGREE',
                 'The Hound resend did not finalize with majority agreement')

    paid_claims = verify_cases(source_parser())
    board_ids = read('TheoryBoard', 'get_ids')
    used, cap, reserved = verify_deposits()
    pool_state = read('TheoryPools', 'get_cap')
    need(pool_state == {'cap': cap, 'deposited': used, 'reserved': reserved},
         'Finalized pool cap state differs from the release journal')
    schedules = verify_live_schedule()
    checks = PROOF.get('verificationCases', [])
    for check in checks:
        if check.get('status') != 'COMPLETE':
            continue
        receipt = PROOF.get('transactions', {}).get(check.get('transactionLabel'))
        need(receipt and receipt == check.get('receipt'), 'Called-it-first receipt does not match the journal')
        need(receipt_success(raw_receipt(receipt)), 'Called-it-first receipt is not successful')
        need(int(check['earlierPoints']) > int(check['laterPoints']) >= 100,
             'The earlier believer did not earn more points on this individual replay')

    runs = PROOF.get('caseRuns', {})
    cases = [(row['id'], runs.get(row['id'], {}).get('status', 'NOT_RUN'))
             for row in PROOF.get('cases', []) + PROOF.get('liveCases', [])]
    cases.extend((row['id'], row.get('status', 'NOT_RUN')) for row in checks)
    count = sum(status == 'COMPLETE' for _, status in cases)
    completion = PROOF.get('caseCompletion', {})
    need(completion.get('total') == len(cases) and completion.get('completed') == count,
         'Recorded case completion does not reconcile with case states')
    status = 'COMPLETE' if cases and count == len(cases) else 'INCOMPLETE'
    print(json.dumps({'status': status, 'contractsVerified': contract_count,
                      'transactionsVerified': tx_count, 'boardIds': board_ids, 'poolState': pool_state,
                      'paidClaims': paid_claims, 'officialLiveSchedules': schedules,
                      'completion': completion, 'cases': dict(cases),
                      'mode': 'read-only', 'userAgent': UA}, indent=2))
    if status == 'INCOMPLETE':
        raise SystemExit(2)


if __name__ == '__main__':
    main()

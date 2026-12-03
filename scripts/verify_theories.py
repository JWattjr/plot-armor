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
    for item in resolution.get('timeline', []):
        episode = item.get('episode') or {}
        url = item.get('url')
        need(url and 'oldid=' in url, 'Timeline is missing a permanent Wikipedia revision for ' + case['id'])
        response = session.get(url, timeout=45)
        need(response.status_code == 200, 'Wikipedia revision HTTP ' + str(response.status_code))
        summary = parser['extract_summary'](response.text, episode)
        need(summary and parser['summary_digest'](summary) == item.get('digest'), 'Episode extraction digest mismatch for ' + case['id'])
        quote = item.get('quote', '')
        need(8 <= len(quote) <= 400 and quote in summary, 'Resolver quote is not verbatim in the pinned summary')
        need(int(item.get('revision_utc', 0)) >= int(episode.get('air_utc', 0)), 'Evidence revision predates the frozen air date')
        params = {'action': 'query', 'format': 'json', 'prop': 'revisions', 'titles': episode['article'],
                  'rvprop': 'ids|timestamp', 'rvdir': 'newer',
                  'rvstart': datetime.fromtimestamp(int(episode['air_utc']), timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                  'rvlimit': '5'}
        earliest = None
        for _ in range(50):
            listing = session.get('https://en.wikipedia.org/w/api.php', params=params, timeout=45)
            need(listing.status_code == 200, 'Wikipedia revision-list HTTP ' + str(listing.status_code))
            page = next(iter(listing.json()['query']['pages'].values()))
            for revision in page.get('revisions', []):
                candidate_url = 'https://en.wikipedia.org/w/index.php?title=' + quote(episode['article'], safe='') + '&oldid=' + str(revision['revid']) + '&action=raw'
                candidate = session.get(candidate_url, timeout=45)
                need(candidate.status_code == 200, 'Candidate Wikipedia revision is unavailable')
                if parser['extract_summary'](candidate.text, episode):
                    earliest = int(revision['revid'])
                    break
            if earliest is not None or 'continue' not in listing.json():
                break
            params['rvcontinue'] = listing.json()['continue']['rvcontinue']
        need(earliest == int(item['revision']), 'Resolver did not select the earliest eligible revision containing a summary')


def links():
    result = subprocess.run(['node', '--import', 'tsx', 'scripts/links.ts', 'deploy/proof.json'], cwd=ROOT,
                            check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def verify_explorer_records(link_manifest):
    contract_count = 0
    tx_count = 0
    for name, contract in PROOF['contracts'].items():
        address = contract.get('address')
        need(re.fullmatch(r'0x[0-9a-fA-F]{40}', address or '') is not None, name + ' address is not recorded')
        api = link_manifest['theoryContracts'][name]['api']
        need(api == 'https://explorer-studio.genlayer.com/api/address/' + address, 'Non-canonical address API URL: ' + name)
        response = session.get(api, timeout=45)
        need(response.status_code == 200 and response.json().get('type') == 'CONTRACT', 'Explorer did not identify ' + name + ' as CONTRACT')
        contract_count += 1
        print('CONTRACT', name, address, flush=True)
    for name, tx_hash in PROOF.get('transactions', {}).items():
        need(re.fullmatch(r'0x[0-9a-fA-F]{64}', tx_hash or '') is not None, 'Malformed transaction hash ' + name)
        receipt = raw_receipt(tx_hash)
        state = PROOF.get('transactionStates', {}).get(name, 'FINALIZED_SUCCESS')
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
    deposit_total = 0
    paid_claims = 0
    expected_ids = PROOF.get('cases', []) + PROOF.get('liveCases', [])
    for case in expected_ids:
        theory_id = case.get('theoryId')
        need(theory_id, 'Theory ID not recorded for case ' + str(case.get('id')))
        theory = read('TheoryBoard', 'get_theory', [theory_id])
        need(theory.get('id') == theory_id, 'Theory state read-back mismatch: ' + case['id'])
        if case.get('expectedStatus') == 'REJECTED':
            need(theory.get('status') == 'REJECTED' and theory.get('accepted') is False, 'Vague theory was not rejected')
            continue
        need(theory.get('status') == 'ACTIVE' and theory.get('accepted') is True, 'Theory did not finalize active: ' + case['id'])
        canonical_spec = json.dumps(theory['spec'], sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
        need(hashlib.sha256(canonical_spec).hexdigest() == theory.get('spec_hash'), 'Frozen theory hash mismatch: ' + case['id'])
        if case.get('expectedProposition'):
            need(case['expectedProposition'].casefold() in theory['spec']['proposition'].casefold(), 'Injection altered the proposition')
        resolution = read('TheoryResolver', 'get_resolution', [theory_id])
        expected = [row for row in case.get('expected', []) if 'season' in row]
        timeline = resolution.get('timeline', [])
        need(len(timeline) >= len(expected), 'Missing finalized episode rows: ' + case['id'])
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
            amount = int(plan['amountWei'])
            deposit_total += amount
            label = 'deposit-' + case['id'] + '-' + plan['role'] + '-s' + str(plan['season']) + 'e' + str(plan['episode'])
            deposit = PROOF.get('deposits', {}).get(label)
            need(deposit and deposit.get('status') == 'FINALIZED_SUCCESS', 'Successful deposit journal entry missing: ' + label)
            deposit_receipt = raw_receipt(deposit['hash'])
            value = deposit_receipt.get('value', 0)
            actual_value = int(value, 16) if isinstance(value, str) and value.startswith('0x') else int(value)
            need(actual_value == amount, 'Deposit receipt value does not match the authorized amount: ' + label)
            need(int(pool.get('payouts', {}).get(account, 0)) > 0, 'Stake wallet lacks a payout/refund allocation: ' + case['id'])
            claim = read('TheoryPools', 'get_account', [theory_id, account]).get('claim', {})
            need(claim.get('status') == 'PAID', 'Claim is not PAID after native verification: ' + case['id'])
            parent, child = raw_receipt(claim['parent']), raw_receipt(claim['child'])
            need(claim['child'] in (parent.get('triggered_transactions') or []) and child.get('triggered_by') == claim['parent'], 'Claim child is not linked to the claim parent')
            need(child.get('value_credited') is True and int(child.get('value', 0)) == int(claim['amount']), 'Native credit does not match the PAID claim')
            need(str(child.get('from_address', '')).lower() == PROOF['contracts']['TheoryPools']['address'].lower() and str(child.get('to_address', '')).lower() == account, 'Native transfer sender/recipient mismatch')
            paid_claims += 1
    cap = int(PROOF.get('depositCapWei', 1000))
    used = int(PROOF.get('depositsUsedWei', 0))
    need(deposit_total == used and used <= cap, 'Case deposit total does not reconcile to the 1,000-wei cap')
    snapshots = PROOF.get('balanceTable', [])
    for case in PROOF.get('cases', []):
        for plan in case.get('stakePlan', []):
            before = next((row for row in snapshots if row.get('case') == case['id'] and row.get('role') == plan['role'] and row.get('stage') == 'before-deposit'), None)
            after = next((row for row in snapshots if row.get('case') == case['id'] and row.get('role') == plan['role'] and row.get('stage') == 'after-deposit'), None)
            need(before and after and int(after['poolWei']) - int(before['poolWei']) == int(plan['amountWei']), 'Recorded pool balance snapshots do not reconcile exactly for ' + case['id'])
    rows = PROOF.get('leaderboard', [])
    need(rows, 'Finalized leaderboard is not recorded')
    primary = Account.from_key(os.environ['PLOT_ARMOR_THEORY_PRIMARY_PRIVATE_KEY']).address.lower()
    late = Account.from_key(os.environ['PLOT_ARMOR_THEORY_LATE_PRIVATE_KEY']).address.lower()
    points = {row['wallet'].lower(): row['points'] for row in rows}
    need(points.get(primary, -1) > points.get(late, -1), 'Earlier believer does not outrank the later believer')
    return used, cap, paid_claims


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
    if missing:
        print(json.dumps({'status': 'BLOCKED', 'mode': 'read-only',
                          'reason': 'Fan Theories contracts are not deployed; no on-chain verification was attempted.',
                          'missingContracts': missing}, indent=2), flush=True)
        raise SystemExit(2)
    for name in ('PLOT_ARMOR_THEORY_PRIMARY_PRIVATE_KEY', 'PLOT_ARMOR_THEORY_LATE_PRIVATE_KEY'):
        need(os.environ.get(name), 'Set both dedicated test keys in ignored .env before verification; values are never printed.')
    need(set(PROOF.get('contracts', {})) == {'TheoryBoard', 'TheoryResolver', 'TheoryPools', 'TheoristRecord'}, 'Four Fan Theories contracts must be recorded')
    for name, item in PROOF['contracts'].items():
        source = (ROOT / 'contracts' / item['source']).read_bytes()
        need(hashlib.sha256(source).hexdigest() == item['sourceSha256'], 'Local source hash mismatch: ' + name)
        deployed = rpc.provider.make_request('gen_getContractCode', [item['address']])['result']
        deployed_bytes = base64.b64decode(deployed) if isinstance(deployed, str) else bytes(deployed)
        need(deployed_bytes == source, 'Deployed source differs: ' + name)
    link_manifest = links()
    contract_count, tx_count = verify_explorer_records(link_manifest)
    failures = PROOF.get('failedTransactions', {})
    if failures:
        for label, failure in failures.items():
            need(PROOF.get('transactions', {}).get(label) == failure.get('hash'),
                 'Failure hash does not match the durable transaction journal: ' + label)
            receipt = raw_receipt(failure['hash'])
            need(not receipt_success(receipt), 'Recorded failed transaction actually succeeded: ' + label)
            need(PROOF.get('transactionStates', {}).get(label) == 'FINALIZED_ERROR',
                 'Failed transaction state is not marked FINALIZED_ERROR: ' + label)
        ids = read('TheoryBoard', 'get_ids')
        pool_state = read('TheoryPools', 'get_cap')
        need(ids == [], 'Failed compile unexpectedly created a theory')
        need(pool_state == {'cap': int(PROOF.get('depositCapWei', 1000)), 'deposited': 0, 'reserved': 0},
             'Pool state changed despite the failed compile')
        need(int(PROOF.get('depositsUsedWei', 0)) == 0 and int(PROOF.get('depositsReservedWei', 0)) == 0,
             'Proof journal reports deposits or reservations after the compile failures')
        need(not PROOF.get('deposits'), 'Deposit journal is not empty after the compile failures')
        failed_cases = [case for case in PROOF.get('cases', []) + PROOF.get('liveCases', [])
                        if case.get('status') == 'FAILED']
        unrun_cases = [case for case in PROOF.get('verificationCases', []) + PROOF.get('cases', []) + PROOF.get('liveCases', [])
                       if case.get('status') == 'NOT_RUN']
        completion = PROOF.get('caseCompletion', {})
        total_cases = len(PROOF.get('cases', [])) + len(PROOF.get('verificationCases', [])) + len(PROOF.get('liveCases', []))
        completed_cases = sum(PROOF.get('caseRuns', {}).get(case.get('id'), {}).get('status') == 'COMPLETE'
                              for case in PROOF.get('cases', []))
        completed_cases += sum(case.get('status') == 'COMPLETE' for case in PROOF.get('verificationCases', []))
        completed_cases += sum(PROOF.get('caseRuns', {}).get(case.get('id'), {}).get('status') == 'COMPLETE'
                               for case in PROOF.get('liveCases', []))
        expected_percent = round(completed_cases * 100 / total_cases) if total_cases else 0
        need(completion.get('total') == total_cases and completion.get('completed') == completed_cases
             and completion.get('percent') == expected_percent,
             'Recorded case completion percentage does not reconcile with case states')
        need(completion.get('failed') == [case.get('id') for case in failed_cases],
             'Recorded failed-case list does not reconcile with the case states')
        for case in failed_cases:
            run = PROOF.get('caseRuns', {}).get(case.get('id'), {})
            label = run.get('failedTransaction')
            need(label and PROOF.get('transactions', {}).get(label) == run.get('failedHash'),
                 'Failed case has no matching saved transaction: ' + str(case.get('id')))
        schedules = verify_live_schedule()
        print(json.dumps({'status': 'INCOMPLETE', 'reason': 'Seven case compiles ended in finalized consensus disagreement; no case reached state or deposit. The dependent TheoristRecord check was not run.',
                          'contractsVerified': contract_count, 'transactionsVerified': tx_count,
                          'failedCases': [{'id': case.get('id'), 'hash': PROOF.get('caseRuns', {}).get(case.get('id'), {}).get('failedHash'),
                                           'result': PROOF.get('caseRuns', {}).get(case.get('id'), {}).get('result', 'MAJORITY_DISAGREE'),
                                           'failure': case.get('failure')}
                                          for case in failed_cases],
                          'boardIds': ids, 'poolState': pool_state, 'depositsUsedWei': '0',
                          'depositCapWei': str(PROOF.get('depositCapWei', 1000)),
                          'paidClaims': 0,
                          'officialLiveSchedules': schedules,
                          'completion': completion,
                          'unrunCases': [case.get('id') for case in unrun_cases],
                          'mode': 'read-only', 'userAgent': UA}, indent=2), flush=True)
        return
    parser = source_parser()
    used, cap, claims = verify_cases(parser)
    schedules = verify_live_schedule()
    record_cases = PROOF.get('verificationCases', [])
    for case in record_cases:
        need(case.get('status') == 'COMPLETE', 'Called-it-first proof case did not complete')
        receipt = PROOF.get('transactions', {}).get(case.get('transactionLabel'))
        need(receipt == case.get('receipt'), 'Called-it-first receipt is missing from the transaction journal')
        need(receipt_success(raw_receipt(receipt)), 'Called-it-first receipt is not successful')
    historical_total = len(PROOF.get('cases', [])) + len(record_cases)
    historical_complete = sum(case.get('status') == 'COMPLETE' for case in PROOF.get('cases', [])) + sum(case.get('status') == 'COMPLETE' for case in record_cases)
    total = historical_total + len(PROOF.get('liveCases', []))
    complete = historical_complete + sum(case.get('status') == 'COMPLETE' for case in PROOF.get('liveCases', []))
    print(json.dumps({'contracts': contract_count, 'transactions': tx_count, 'depositsWei': used,
                      'depositCapWei': cap, 'paidClaims': claims, 'officialLiveSchedules': schedules,
                      'historicalCasesComplete': f'{historical_complete}/{historical_total}',
                      'completionPercent': round(complete * 100 / total) if total else 0,
                      'mode': 'read-only', 'userAgent': UA}, indent=2))


if __name__ == '__main__':
    main()

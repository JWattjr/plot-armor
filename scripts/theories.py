"""Resumable Fan Theories deployment and one-time StudioNet replay runner.

Hashes are written before polling. A finalized failure locks its transaction label
and its case, while independent cases continue once each.
"""
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV = ROOT / '.env'
PROOF = ROOT / 'deploy/proof-theories.json'


def load_env():
    if ENV.exists():
        for raw in ENV.read_text(encoding='utf8').splitlines():
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            if line.startswith('export '):
                line = line[7:].strip()
            key, sep, value = line.partition('=')
            if sep:
                value = value.strip().strip('"').strip("'")
                os.environ.setdefault(key.strip(), value)


load_env()
from chain import ROOT as CHAIN_ROOT, client, fees, final, raw, read, signer, successful

assert CHAIN_ROOT == ROOT
NAMES = ('TheoryBoard', 'TheoryResolver', 'TheoryPools', 'TheoristRecord')
SOURCES = {
    'TheoryBoard': ('theory_board.py', 'Judgment: compile and freeze falsifiable theories and dated episode ranges.'),
    'TheoryResolver': ('theory_resolver.py', 'Judgment: resolve one fixed episode summary per transaction.'),
    'TheoryPools': ('theory_pools.py', 'Deterministic BELIEVE/DOUBT pools, refunds, and verified native claims.'),
    'TheoristRecord': ('theorist_record.py', 'Deterministic called-it-first points from finalized results.'),
}
DEPLOYMENT_SET = 'evidence-verified-compile-v1'


def receipt_stem(label):
    return 'theories-' + DEPLOYMENT_SET + '-' + re.sub(r'[^a-zA-Z0-9_.-]+', '-', label)


def load_proof():
    return json.loads(PROOF.read_text(encoding='utf8'))


def save(p):
    temp = PROOF.with_suffix('.json.tmp')
    temp.write_text(json.dumps(p, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
    temp.replace(PROOF)


def address(p, name):
    value = p.get('contracts', {}).get(name, {}).get('address')
    if not value or not re.fullmatch(r'0x[0-9a-fA-F]{40}', value):
        raise RuntimeError(name + ' deployment address is missing')
    return value


def check_failure_lock(p, label):
    failures = p.get('failedTransactions', {})
    if label in failures:
        raise RuntimeError('Refusing to rerun finalized failure ' + label + ': ' + str(failures[label]))


def case_transaction_labels(p, case_id):
    prefixes = (
        'compile-' + case_id, 'prepare-' + case_id + '-', 'deposit-' + case_id + '-',
        'resolve-' + case_id + '-', 'settle-' + case_id, 'claim-' + case_id + '-',
        'verify-' + case_id + '-', 'record-' + case_id,
    )
    return {label: tx_hash for label, tx_hash in p.get('transactions', {}).items()
            if any(label == prefix or label.startswith(prefix) for prefix in prefixes)}


def mark_case_problem(p, item, error):
    case_id = item['id']
    reason = str(error)
    transactions = case_transaction_labels(p, case_id)
    failed = [label for label in transactions if label in p.get('failedTransactions', {})]
    failure_details = {}
    if failed:
        label = failed[0]
        receipt_file = 'deploy/receipts/' + receipt_stem(label) + '.json'
        receipt_path = ROOT / receipt_file
        if receipt_path.is_file():
            receipt = json.loads(receipt_path.read_text(encoding='utf8'))
            consensus = receipt.get('consensus_data') or {}
            leader = (consensus.get('leader_receipt') or [{}])[0]
            if not leader:
                rounds = (receipt.get('consensus_history') or {}).get('consensus_results', [])
                leader = ((rounds[-1].get('leader_result') or [{}])[0] if rounds else {})
            leader_result = ''
            try:
                leader_result = base64.b64decode(leader.get('result', '')).decode('utf8', 'replace').lstrip('\x00\x01')
            except Exception:
                pass
            execution = receipt.get('txExecutionResultName')
            result = receipt.get('result_name', receipt.get('resultName'))
            if leader_result.startswith('[EXPECTED]'):
                reason = ('Finalized ' + str(result) + ' with a fail-closed contract validation error: ' +
                          leader_result + '. No theory state was read back; this case was not retried.')
                failure_details['leaderError'] = leader_result
            else:
                reason = 'Transaction ' + label + ' finalized with ' + str(result) + '; the write was not retried.'
            failure_details.update({'execution': execution, 'result': result,
                                    'receiptFile': receipt_file})
            p['failedTransactions'][label].update(failure_details)
    pending = [label for label in transactions
               if p.get('transactionStates', {}).get(label) == 'SUBMITTED' and label not in failed]
    waiting_for_summary = 'Evidence is unavailable.' in reason
    status = 'PENDING' if pending or waiting_for_summary else 'FAILED'
    run = p.setdefault('caseRuns', {}).setdefault(case_id, {})
    run.update({'status': status, 'reason': reason, 'caseTransactions': transactions})
    if status == 'PENDING':
        run['pendingTransactions'] = pending
    else:
        run['failedAt'] = datetime.now(timezone.utc).isoformat()
        if failed:
            label = failed[0]
            run.update({'failedTransaction': label, 'failedHash': transactions[label],
                        'result': p['failedTransactions'][label].get('result'),
                        **failure_details})
            p.setdefault('receiptFiles', {})[label] = failure_details.get(
                'receiptFile', 'deploy/receipts/' + receipt_stem(label) + '.json')
    item['status'] = status
    item['failure'] = reason
    if case_id == 'jon-parentage':
        dependent = p.setdefault('verificationCases', [{}])[0]
        dependent.update({'status': 'NOT_RUN', 'blockedBy': case_id, 'reason': reason})
    save(p)
    print('CASE_' + status, case_id, json.dumps({'reason': reason, 'transactions': transactions}), flush=True)
    return status


def verify_frozen_schedule(item, spec):
    expected = item.get('expectedFrozenRange')
    if expected:
        episodes = spec.get('episodes', [])
        numbers = [int(row.get('episode', -1)) for row in episodes]
        wanted = list(range(int(expected['start']), int(expected['end']) + 1))
        if numbers != wanted:
            raise RuntimeError('Compiled episode range differs from the pinned expected range for ' + item['id'])
        if spec.get('episode_range') != {'season': int(item['expirySeason']),
                                         'start': wanted[0], 'end': wanted[-1]}:
            raise RuntimeError('Compiled range metadata does not match its frozen rows for ' + item['id'])
    fixture = item.get('preAirFixture')
    if fixture:
        from urllib.parse import quote
        fixture_root = ROOT / 'tests/fixtures'
        meta = json.loads((fixture_root / (fixture + '.json')).read_text(encoding='utf8'))
        raw_text = (fixture_root / (fixture + '.wiki')).read_text(encoding='utf8')[:65000]
        expected_digest = hashlib.sha256(raw_text.encode('utf8')).hexdigest()
        if (spec.get('article') != meta.get('title')
                or int(spec.get('source_revision', 0)) != int(meta.get('revision', 0))
                or spec.get('source_digest') != expected_digest):
            raise RuntimeError('Compiled article, pinned revision, or digest differs from the verified fixture for ' + item['id'])
        expected_url = ('https://en.wikipedia.org/w/index.php?title=' + quote(meta['title'], safe='') +
                        '&oldid=' + str(meta['revision']) + '&action=raw')
        if spec.get('source_url') != expected_url:
            raise RuntimeError('Compiled source URL does not identify its pinned revision for ' + item['id'])
    air_date = item.get('expectedAirDate')
    if air_date:
        from datetime import date
        expected_day = date.fromisoformat(air_date)
        matching = [row for row in spec.get('episodes', [])
                    if int(row.get('season', -1)) == int(item['expirySeason'])
                    and int(row.get('episode', -1)) == int(item.get('expectedEpisode', -1))]
        if len(matching) != 1 or datetime.fromtimestamp(int(matching[0]['air_utc']), timezone.utc).date() != expected_day:
            raise RuntimeError('Compiled episode air date differs from the verified schedule for ' + item['id'])


def prepare_redeployment(p):
    if p.get('deploymentSet') == DEPLOYMENT_SET:
        return
    old = {
        'set': p.get('deploymentSet', 'parser-failed-v0'),
        'status': 'SUPERSEDED',
        'reason': 'Replaced after validator disagreement on free-form compile wording; the original receipts are retained.',
        'contracts': p.get('contracts', {}), 'transactions': p.get('transactions', {}),
        'receiptFiles': p.get('receiptFiles', {}), 'transactionStates': p.get('transactionStates', {}),
        'failedTransactions': p.get('failedTransactions', {}), 'caseRuns': p.get('caseRuns', {}),
        'deposits': p.get('deposits', {}),
    }
    if any((old['contracts'], old['transactions'], old['failedTransactions'])):
        p.setdefault('supersededDeployments', []).append(old)
    p['deploymentSet'] = DEPLOYMENT_SET
    p['contracts'] = {name: {'address': None, 'source': file, 'role': role}
                      for name, (file, role) in SOURCES.items()}
    p['transactions'] = {}
    p['receiptFiles'] = {}
    p['transactionStates'] = {}
    p['failedTransactions'] = {}
    p['caseRuns'] = {}
    p['deposits'] = {}
    p['depositsUsedWei'] = '0'
    p['depositsReservedWei'] = '0'
    p['balanceTable'] = []
    p['leaderboard'] = []
    p['verificationCases'] = [{
        'id': 'theorist-record-earliest-believer', 'label': 'Historical replay',
        'status': 'NOT_RUN', 'parentCase': 'jon-parentage',
        'transactionLabel': 'record-jon-parentage',
    }]
    for item in p.get('cases', []) + p.get('liveCases', []):
        item['status'] = 'NOT_RUN'
        for field in ('theoryId', 'compiled', 'failure', 'timeline', 'resolution', 'pool', 'proofLinks'):
            item.pop(field, None)
    p.pop('compileBlockedReason', None)
    p['sourceCommit'] = None
    p.setdefault('limitations', {})['theoryCompilation'] = 'Schedule-only compilation and post-air summary availability are implemented in the current source set; historical outcomes remain pending until finalized.'
    p['limitations']['liveSettlement'] = 'Scrubs S2E10 is scheduled for 9 December 2026; it remains pending until a non-empty post-air summary is available, or VOID with refunds if none exists by 16 December 2026.'
    p['limitations']['voidRefund'] = 'VOID/refund is test-only unless a real live theory reaches its air-date-plus-seven-day evidence deadline; no live VOID is manufactured.'
    p['redeploymentPreparedAt'] = datetime.now(timezone.utc).isoformat()
    update_case_completion(p)


def status_final(receipt):
    return receipt and receipt.get('status_name', receipt.get('statusName', receipt.get('status'))) in ('FINALIZED', 7, '7')


def write_tx(c, p, label, *, contract=None, method=None, args=None, value=0, code=None, constructor_args=None, heavy=False, signer_index=0):
    check_failure_lock(p, label)
    failures = p.setdefault('failedTransactions', {})
    if label in failures:
        raise RuntimeError('Refusing to rerun finalized failure ' + label)
    hashes = p.setdefault('transactions', {})
    tx_client = c if signer_index == 0 else client(signer_index)
    if label not in hashes:
        budget = fees(tx_client, heavy=heavy or code is not None or method in ('compile_theory', 'rehearse_theory', 'resolve_episode'))
        sent = tx_client.deploy_contract(code, args=constructor_args or [], fees=budget) if code is not None else tx_client.write_contract(
            contract, method, args=args or [], value=value, fees=budget)
        tx_hash = sent.hex() if hasattr(sent, 'hex') else str(sent)
        if not tx_hash.startswith('0x'):
            tx_hash = '0x' + tx_hash
        hashes[label] = tx_hash
        p.setdefault('transactionStates', {})[label] = 'SUBMITTED'
        save(p)  # durable before polling
    tx_hash = hashes[label]
    receipt_name = receipt_stem(label)
    try:
        receipt = final(tx_client, tx_hash, receipt_name)
    except Exception as error:
        current = raw(tx_client, tx_hash)
        if status_final(current) and not successful(current):
            failures[label] = {'hash': tx_hash, 'state': 'FINALIZED_ERROR',
                               'result': current.get('result_name', current.get('resultName'))}
            p['transactionStates'][label] = 'FINALIZED_ERROR'
            save(p)
        raise
    receipt_files = p.setdefault('receiptFiles', {})
    receipt_files[label] = 'deploy/receipts/' + receipt_name + '.json'
    children = []
    for index, child_hash in enumerate(receipt.get('triggered_transactions') or []):
        child_label = label + '-child-' + str(index)
        hashes[child_label] = child_hash
        p['transactionStates'][child_label] = 'SUBMITTED'
        save(p)
        child_name = receipt_stem(child_label)
        try:
            child = final(tx_client, child_hash, child_name)
        except Exception as error:
            current = raw(tx_client, child_hash)
            if status_final(current) and not successful(current):
                failures[child_label] = {'hash': child_hash, 'state': 'FINALIZED_ERROR',
                                         'result': current.get('result_name', current.get('resultName'))}
                p['transactionStates'][child_label] = 'FINALIZED_ERROR'
                save(p)
            raise
        receipt_files[child_label] = 'deploy/receipts/' + child_name + '.json'
        p['transactionStates'][child_label] = 'FINALIZED_SUCCESS'
        children.append(child_hash)
        save(p)
    p['transactionStates'][label] = 'FINALIZED_SUCCESS'
    save(p)
    return receipt


def native_balance(c, who):
    result = c.provider.make_request('eth_getBalance', [who, 'latest'])['result']
    return int(result, 16) if isinstance(result, str) and result.startswith('0x') else int(result)


def record_balance(p, case_id, stage, role, wallet, pool_address, c, deposited=0):
    if any(row.get('case') == case_id and row.get('stage') == stage and row.get('role') == role
           for row in p.get('balanceTable', [])):
        return next(row for row in p['balanceTable']
                    if row.get('case') == case_id and row.get('stage') == stage and row.get('role') == role)
    row = {'case': case_id, 'stage': stage, 'role': role, 'wallet': wallet.lower(),
           'walletWei': str(native_balance(c, wallet)), 'poolAddress': pool_address,
           'poolWei': str(native_balance(c, pool_address)), 'depositedWei': str(deposited)}
    p.setdefault('balanceTable', []).append(row)
    save(p)
    return row


def deploy(c, p):
    print('Deploying four new Fan Theories contracts; existing Plot Armor contracts are untouched.', flush=True)
    if not p.get('sourceCommit'):
        p['sourceCommit'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        save(p)
    for name in NAMES:
        spec = p.setdefault('contracts', {}).get(name, {})
        if spec.get('address') and re.fullmatch(r'0x[0-9a-fA-F]{40}', spec['address']):
            continue
        file, role = SOURCES[name]
        source = (ROOT / 'contracts' / file).read_text(encoding='utf8')
        args = [] if name == 'TheoryBoard' else [address(p, 'TheoryBoard')]
        if name == 'TheoryPools':
            args = [address(p, 'TheoryBoard'), address(p, 'TheoryResolver')]
        if name == 'TheoristRecord':
            args = [address(p, 'TheoryBoard'), address(p, 'TheoryResolver'), address(p, 'TheoryPools')]
        receipt = write_tx(c, p, 'deploy-' + name, code=source, constructor_args=args, heavy=True)
        deployed = receipt.get('recipient') or receipt.get('contract_address')
        if not isinstance(deployed, str) or not re.fullmatch(r'0x[0-9a-fA-F]{40}', deployed):
            raise RuntimeError('Deployment finalized but its contract address was not returned. Saved hash: ' + p['transactions']['deploy-' + name])
        p['contracts'][name] = {'address': deployed, 'source': file,
            'sourceSha256': hashlib.sha256(source.encode()).hexdigest(), 'role': role}
        p['network'] = {'name': 'StudioNet', 'chainId': 61999, 'rpc': 'https://studio.genlayer.com/api'}
        save(p)
        print('DEPLOYED', name, deployed, p['transactions']['deploy-' + name], flush=True)
    # Constructor state reads are independent confirmation of each deployment.
    if not p.get('caseRuns'):
        assert read(c, address(p, 'TheoryBoard'), 'get_ids') == []
        assert read(c, address(p, 'TheoryPools'), 'get_cap') == {'cap': 1000, 'deposited': 0, 'reserved': 0}
        assert read(c, address(p, 'TheoristRecord'), 'leaderboard') == []
        print('All four deployed contracts returned their expected initialized state.', flush=True)


def account_for(role):
    return signer(0 if role == 'primary' else 1)


def compile_case(c, p, item, historical=True):
    if item.get('theoryId'):
        result = read(c, address(p, 'TheoryBoard'), 'get_theory', [item['theoryId']])
        theory_id = item['theoryId']
    else:
        p.setdefault('caseRuns', {}).setdefault(item['id'], {'status': 'RUNNING', 'startedAt': datetime.now(timezone.utc).isoformat()})
        save(p)
        caller = account_for('primary')
        if historical:
            epoch = int(datetime.fromisoformat(item['asOfUtc'].replace('Z', '+00:00')).timestamp())
            method, args = 'rehearse_theory', [item['theory'], item['show'], int(item['expirySeason']), epoch]
        else:
            method, args = 'compile_theory', [item['theory'], item['show'], int(item['expirySeason'])]
        write_tx(c, p, 'compile-' + item['id'], contract=address(p, 'TheoryBoard'), method=method, args=args, heavy=True)
        theory_id = read(c, address(p, 'TheoryBoard'), 'get_latest_theory', [caller.address.lower()])
        if not re.fullmatch(r'theory-\d+', theory_id or ''):
            raise RuntimeError('Finalized compilation did not update the sender read-back for ' + item['id'])
        result = read(c, address(p, 'TheoryBoard'), 'get_theory', [theory_id])
    expected_status = item.get('expectedStatus', 'ACTIVE')
    if result.get('status') != expected_status or bool(result.get('accepted')) != (expected_status == 'ACTIVE'):
        raise RuntimeError('Compilation state differs from expected ' + expected_status + ' for ' + item['id'])
    if result.get('text') != item['theory']:
        raise RuntimeError('Finalized theory input differs from the scripted case: ' + item['id'])
    if expected_status == 'ACTIVE':
        verify_frozen_schedule(item, result['spec'])
        expected = [row for row in item.get('expected', []) if 'season' in row]
        episode_rows = result['spec']['episodes']
        for row in expected:
            if not any((ep['season'], ep['episode']) == (row['season'], row['episode']) for ep in episode_rows):
                raise RuntimeError('Frozen range does not contain expected episode ' + str(row) + ' for ' + item['id'])
        if item.get('expectedProposition'):
            prop = result['spec']['proposition'].casefold()
            if prop.rstrip('.') != item['expectedProposition'].casefold().rstrip('.'):
                raise RuntimeError('Injection changed the expected proposition for ' + item['id'])
    item['theoryId'] = theory_id
    item['compiled'] = result.get('spec')
    item['status'] = result.get('status')
    p['caseRuns'][item['id']].update({'status': 'COMPILED', 'theoryId': theory_id})
    save(p)
    return result


def stake(c, p, item, plan):
    case_id, theory_id = item['id'], item['theoryId']
    role = plan['role']
    account = account_for(role)
    pool_address = address(p, 'TheoryPools')
    resolver = read(c, address(p, 'TheoryResolver'), 'get_resolution', [theory_id])
    theory = read(c, address(p, 'TheoryBoard'), 'get_theory', [theory_id])
    current = theory['spec']['episodes'][resolver.get('index', 0)]
    if (current['season'], current['episode']) != (int(plan['season']), int(plan['episode'])):
        raise RuntimeError('Stake plan episode does not match the resolver’s active episode: ' + case_id)
    amount = int(plan['amountWei'])
    cap = int(p.get('depositCapWei', 1000))
    deposits = p.setdefault('deposits', {})
    label = 'deposit-' + case_id + '-' + role + '-s' + str(plan['season']) + 'e' + str(plan['episode'])
    if label not in deposits:
        used = int(p.get('depositsUsedWei', '0'))
        reserved = sum(int(row['amountWei']) for row in deposits.values() if row.get('status') == 'RESERVED')
        if used + reserved + amount > cap:
            p['depositCapExceeded'] = {'case': case_id, 'amountWei': str(amount), 'usedWei': str(used), 'capWei': str(cap)}
            save(p)
            raise RuntimeError('AUTHORIZED DEPOSIT CAP WOULD BE EXCEEDED; no deposit was sent')
        deposits[label] = {'case': case_id, 'role': role, 'amountWei': str(amount), 'status': 'RESERVED'}
        p['depositsReservedWei'] = str(reserved + amount)
        save(p)
    row = deposits[label]
    ticket = row.get('ticket')
    if not ticket:
        write_tx(c, p, 'prepare-' + case_id + '-' + role + '-s' + str(plan['episode']),
                 contract=pool_address, method='prepare_stake',
                 args=[theory_id, int(plan['sideIndex']), amount], signer_index=0 if role == 'primary' else 1)
        ticket = read(c, pool_address, 'get_latest_ticket', [account.address.lower()])
        ticket_data = read(c, pool_address, 'get_ticket', [ticket])
        if ticket_data.get('theory') != theory_id or ticket_data.get('wallet') != account.address.lower() or int(ticket_data.get('amount', -1)) != amount or int(ticket_data.get('side', -1)) != int(plan['sideIndex']):
            raise RuntimeError('Finalized ticket does not match the requested wallet, episode, side, and amount.')
        row['ticket'] = ticket
        row['expires'] = int(ticket_data['expires'])
        save(p)
    else:
        ticket_data = read(c, pool_address, 'get_ticket', [ticket])
    if ticket_data.get('used'):
        # Verify the same finalized deposit after resuming a saved transaction.
        if label not in p.get('transactions', {}):
            raise RuntimeError('Pool entry exists without a durable deposit hash; refusing to treat it as a new scripted deposit.')
        write_tx(c, p, label, contract=pool_address, method='deposit', args=[ticket], value=amount,
                 signer_index=0 if role == 'primary' else 1)
        resumed_pool = read(c, pool_address, 'get_pool', [theory_id])
        entry_key = account.address.lower() + ':' + str(ticket_data.get('episode_index'))
        entry = resumed_pool.get('entries', {}).get(entry_key, {})
        if (row.get('beforePoolTotal') is None or int(resumed_pool.get('total', 0)) != int(row['beforePoolTotal']) + amount
                or entry.get('wallet') != account.address.lower()
                or int(entry.get('amount', -1)) != amount
                or int(entry.get('side', -1)) != int(plan['sideIndex'])
                or int(entry.get('episode', -1)) != int(plan['episode'])):
            raise RuntimeError('Resumed deposit receipt does not match the exact pool increase and entry state.')
        row['status'] = 'FINALIZED_SUCCESS'
        row['hash'] = p.get('transactions', {}).get(label)
        p['depositsUsedWei'] = str(sum(int(entry['amountWei']) for entry in deposits.values()
                                       if entry.get('status') == 'FINALIZED_SUCCESS'))
        p['depositsReservedWei'] = str(sum(int(entry['amountWei']) for entry in deposits.values()
                                           if entry.get('status') == 'RESERVED'))
        save(p)
        record_balance(p, case_id, 'after-deposit', role, account.address, pool_address, c, amount)
        return
    before_pool = read(c, pool_address, 'get_pool', [theory_id])
    before_total = int(before_pool.get('total', 0))
    row['beforePoolTotal'] = before_total
    save(p)
    record_balance(p, case_id, 'before-deposit', role, account.address, pool_address, c, amount)
    write_tx(c, p, label, contract=pool_address, method='deposit', args=[ticket], value=amount,
             signer_index=0 if role == 'primary' else 1)
    row['status'] = 'FINALIZED_SUCCESS'
    row['hash'] = p['transactions'][label]
    p['depositsUsedWei'] = str(sum(int(entry['amountWei']) for entry in deposits.values()
                                   if entry.get('status') == 'FINALIZED_SUCCESS'))
    p['depositsReservedWei'] = str(sum(int(entry['amountWei']) for entry in deposits.values()
                                       if entry.get('status') == 'RESERVED'))
    save(p)
    ticket_data = read(c, pool_address, 'get_ticket', [ticket])
    after_pool = read(c, pool_address, 'get_pool', [theory_id])
    if not ticket_data.get('used') or int(after_pool.get('total', 0)) != before_total + amount:
        raise RuntimeError('Finalized deposit did not match its ticket and exact pool balance increase.')
    record_balance(p, case_id, 'after-deposit', role, account.address, pool_address, c, amount)


def resolve(c, p, item, stop_after=None):
    theory_id = item['theoryId']
    expected = [row for row in item.get('expected', []) if 'season' in row]
    result_address = address(p, 'TheoryResolver')
    while True:
        record = read(c, result_address, 'get_resolution', [theory_id])
        status = record.get('status', 'ACTIVE')
        if status in ('CONFIRMED', 'DEBUNKED', 'VOID'):
            break
        if status not in ('ACTIVE', 'WAITING'):
            raise RuntimeError('Unexpected resolver state ' + str(status) + ' for ' + item['id'])
        if stop_after and len(record.get('timeline', [])) >= stop_after and status == 'ACTIVE':
            break
        index = int(record.get('index', 0))
        episodes = item['compiled']['episodes']
        if index >= len(episodes):
            raise RuntimeError('Resolver index exceeds the frozen episode list.')
        episode = episodes[index]
        attempt = int(record.get('attempt', 0)) + 1
        name = 'resolve-' + item['id'] + '-s' + str(episode['season']) + 'e' + str(episode['episode']) + '-a' + str(attempt)
        write_tx(c, p, name, contract=result_address, method='resolve_episode', args=[theory_id], heavy=True)
        record = read(c, result_address, 'get_resolution', [theory_id])
        if record.get('status') == 'WAITING':
            pending = record.get('episode_pending', {})
            previous_cursor = p['caseRuns'][item['id']].get('evidenceCursor')
            if pending.get('cursor') and pending['cursor'] != previous_cursor:
                p['caseRuns'][item['id']]['evidenceCursor'] = pending['cursor']
                save(p)
                continue
            raise RuntimeError('Evidence is unavailable. Saved the finalized WAITING state; do not force a verdict. Resume after the source is reachable or report the case.')
        p['caseRuns'][item['id']].pop('evidenceCursor', None)
        timeline = record.get('timeline', [])
        if timeline:
            position = len(timeline) - 1
            if position < len(expected) and (timeline[-1]['episode']['season'], timeline[-1]['episode']['episode']) == (expected[position]['season'], expected[position]['episode']):
                if timeline[-1].get('verdict') != expected[position]['verdict']:
                    raise RuntimeError('Resolved verdict differs from expected source-supported outcome for ' + item['id'])
        item['timeline'] = timeline
        item['status'] = record.get('status')
        p.setdefault('caseRuns', {}).setdefault(item['id'], {})['timeline'] = timeline
        save(p)
        if stop_after and len(timeline) >= stop_after and record.get('status') == 'ACTIVE':
            break
    if status in ('CONFIRMED', 'DEBUNKED', 'VOID') and item.get('expectedStatus') != 'REJECTED' and item.get('expectedTerminal') and status != item['expectedTerminal']:
        raise RuntimeError('Terminal resolver status mismatch for ' + item['id'] + ': ' + str(status))
    item['timeline'] = record.get('timeline', [])
    item['status'] = status
    p.setdefault('caseRuns', {}).setdefault(item['id'], {}).update({'status': 'RESOLVED' if status in ('CONFIRMED', 'DEBUNKED', 'VOID') else 'ADVANCED', 'terminal': status})
    save(p)
    return record


def settle_claims(c, p, item, record):
    theory_id = item['theoryId']
    pool_address = address(p, 'TheoryPools')
    resolver_status = record['status']
    if resolver_status not in ('CONFIRMED', 'DEBUNKED', 'VOID'):
        raise RuntimeError('Cannot settle before a finalized terminal result.')
    pool = read(c, pool_address, 'get_pool', [theory_id])
    if not pool:
        raise RuntimeError('No recorded pool exists for a staked case.')
    deadlines = [int(value) for value in pool.get('entry_deadlines', {}).values()]
    cutoff = max(deadlines or [0])
    if time.time() < cutoff:
        wait = int(cutoff - time.time())
        print('Waiting for the replay ticket window to close:', wait, 'seconds', flush=True)
        while time.time() < cutoff:
            time.sleep(min(30, max(1, cutoff - time.time())))
    pool = read(c, pool_address, 'get_pool', [theory_id])
    if pool.get('status') != 'SETTLED':
        write_tx(c, p, 'settle-' + item['id'], contract=pool_address, method='settle', args=[theory_id])
        pool = read(c, pool_address, 'get_pool', [theory_id])
    expected_terminal = resolver_status
    if pool.get('status') != 'SETTLED' or pool.get('terminal') != expected_terminal:
        raise RuntimeError('Pool finalization does not match the resolver terminal state.')
    p.setdefault('caseRuns', {}).setdefault(item['id'], {})['pool'] = pool
    save(p)
    if resolver_status != 'VOID' and pool.get('winner') not in (0, 1):
        raise RuntimeError('Expected a paid side but no winning side was selected.')
    for plan in item.get('stakePlan', []):
        account = account_for(plan['role'])
        wallet = account.address.lower()
        amount = int(pool.get('payouts', {}).get(wallet, 0))
        if amount <= 0:
            raise RuntimeError('Expected stake wallet has no finalized payout/refund allocation: ' + item['id'] + ' ' + plan['role'])
        account_state = read(c, pool_address, 'get_account', [theory_id, wallet])
        previous = account_state.get('claim', {})
        if previous.get('status') != 'PAID':
            attempt = int(previous.get('attempt', 0)) + 1
            claim_label = 'claim-' + item['id'] + '-' + plan['role']
            record_balance(p, item['id'], 'before-claim', plan['role'], wallet, pool_address, c)
            signer_index = 0 if plan['role'] == 'primary' else 1
            parent = write_tx(c, p, claim_label, contract=pool_address, method='claim', args=[theory_id, attempt], signer_index=signer_index)
            children = parent.get('triggered_transactions') or []
            if len(children) != 1:
                raise RuntimeError('Claim must emit exactly one native transfer child.')
            child_hash = children[0]
            if not child_hash:
                raise RuntimeError('Claim child hash missing.')
            account_state = read(c, pool_address, 'get_account', [theory_id, wallet])
            if account_state.get('claim', {}).get('status') != 'PENDING':
                raise RuntimeError('Claim did not remain pending before native credit verification.')
            verify_label = 'verify-' + item['id'] + '-' + plan['role']
            write_tx(c, p, verify_label, contract=pool_address, method='verify_claim',
                     args=[theory_id, wallet, attempt, p['transactions'][claim_label], child_hash], heavy=True, signer_index=signer_index)
        account_state = read(c, pool_address, 'get_account', [theory_id, wallet])
        claim = account_state.get('claim', {})
        if claim.get('status') != 'PAID' or int(claim.get('amount', 0)) != amount:
            raise RuntimeError('Claim did not reach PAID after the expected verified native credit.')
        child_receipt = raw(c, claim['child'])
        if not child_receipt or child_receipt.get('value_credited') is not True:
            raise RuntimeError('PAID claim has no native child with value_credited=true.')
        record_balance(p, item['id'], 'after-verified-paid', plan['role'], wallet, pool_address, c)
        p.setdefault('caseRuns', {}).setdefault(item['id'], {}).setdefault('claims', {})[plan['role']] = claim
        save(p)
    record_tx = 'record-' + item['id']
    write_tx(c, p, record_tx, contract=address(p, 'TheoristRecord'), method='record_finalized', args=[theory_id])
    leaderboard = read(c, address(p, 'TheoristRecord'), 'leaderboard')
    p['leaderboard'] = leaderboard
    p.setdefault('caseRuns', {}).setdefault(item['id'], {}).update({'status': 'COMPLETE', 'leaderboard': leaderboard})
    save(p)
    return pool


def replay_cases(c, p):
    compiled_cases = []
    for item in p.get('cases', []):
        prior_status = p.get('caseRuns', {}).get(item['id'], {}).get('status')
        if prior_status == 'FAILED' or item.get('status') == 'FAILED':
            print('CASE_SKIPPED_FAILED', item['id'], 'saved failure is not retried', flush=True)
            continue
        if prior_status == 'COMPLETE':
            print('CASE_SKIPPED_COMPLETE', item['id'], flush=True)
            continue
        try:
            result = compile_case(c, p, item, historical=True)
            expected_status = item.get('expectedStatus', 'ACTIVE')
            if result.get('status') != expected_status:
                raise RuntimeError('Historical theory did not compile as expected ' + expected_status + ': ' + item['id'])
            if expected_status == 'REJECTED' or not item.get('stakePlan'):
                p.setdefault('caseRuns', {}).setdefault(item['id'], {}).update({
                    'status': 'COMPLETE', 'theoryId': item.get('theoryId'),
                    'terminal': 'COMPILE_ONLY' if expected_status == 'ACTIVE' else 'REJECTED'})
                save(p)
                item['status'] = expected_status
            else:
                compiled_cases.append(item)
        except Exception as error:
            mark_case_problem(p, item, error)

    # Complete the small, authorized stakes only for cases whose read-back passed.
    for item in compiled_cases:
        if p.get('caseRuns', {}).get(item['id'], {}).get('status') == 'PENDING':
            continue
        try:
            for plan in item.get('stakePlan', []):
                if item['id'] == 'jon-parentage' and int(plan['episode']) != 8:
                    continue
                stake(c, p, item, plan)
        except Exception as error:
            mark_case_problem(p, item, error)

    for item in compiled_cases:
        if p.get('caseRuns', {}).get(item['id'], {}).get('status') in ('FAILED', 'PENDING'):
            continue
        try:
            # Jon's second entry is after the first NOT_ADDRESSED episode.
            if item['id'] == 'jon-parentage':
                record = resolve(c, p, item, stop_after=1)
                if record.get('status') not in ('CONFIRMED', 'DEBUNKED', 'VOID'):
                    next_plan = next(plan for plan in item['stakePlan'] if int(plan['episode']) == 9)
                    stake(c, p, item, next_plan)
                    record = resolve(c, p, item)
            else:
                record = resolve(c, p, item)
            settle_claims(c, p, item, record)
        except Exception as error:
            mark_case_problem(p, item, error)
    p['casesRunAt'] = datetime.now(timezone.utc).isoformat()
    p['depositsUsedWei'] = str(sum(int(row['amountWei']) for row in p.get('deposits', {}).values() if row.get('status') == 'FINALIZED_SUCCESS'))
    save(p)
    if p.get('leaderboard'):
        by_wallet = {row['wallet'].lower(): int(row['points']) for row in p['leaderboard']}
        primary = account_for('primary').address.lower()
        late = account_for('late').address.lower()
        if primary not in by_wallet or late not in by_wallet or by_wallet[primary] <= by_wallet[late]:
            raise RuntimeError('Called-it-first leaderboard does not rank the earlier correct believer above the late entry.')
        check = p.setdefault('verificationCases', [{}])[0]
        check.update({'status': 'COMPLETE', 'earlierWallet': primary, 'laterWallet': late,
                      'earlierPoints': by_wallet[primary], 'laterPoints': by_wallet[late],
                      'receipt': p.get('transactions', {}).get(check.get('transactionLabel', 'record-jon-parentage'))})
        check['proofLinks'] = ([{'label': check.get('transactionLabel', 'record-jon-parentage'),
                                 'hash': check['receipt']}]
                               if check.get('receipt') else [])
        save(p)
    update_case_completion(p)


def update_case_completion(p):
    rows = [(item['id'], p.get('caseRuns', {}).get(item['id'], {}).get('status', item.get('status', 'NOT_RUN')))
            for item in p.get('cases', [])]
    rows.extend((item.get('id', 'theorist-record-earliest-believer'), item.get('status', 'NOT_RUN'))
                for item in p.get('verificationCases', []))
    rows.extend((item['id'], p.get('caseRuns', {}).get(item['id'], {}).get('status', item.get('status', 'NOT_RUN')))
                for item in p.get('liveCases', []))
    completed = [name for name, status in rows if status == 'COMPLETE']
    failed = [name for name, status in rows if status == 'FAILED']
    pending = [name for name, status in rows if status == 'PENDING']
    not_run = [name for name, status in rows if status not in ('COMPLETE', 'FAILED', 'PENDING')]
    total = len(rows)
    p['caseCompletion'] = {'completed': len(completed), 'total': total,
                           'percent': (len(completed) * 100 // total) if total else 0,
                           'failed': failed, 'pending': pending, 'notRun': not_run}
    save(p)


def compile_live(c, p):
    live = p.get('liveCases', [])
    if len(live) not in (1, 2):
        raise RuntimeError('Configure one or two official-schedule live theory cases.')
    for item in live:
        if p.get('caseRuns', {}).get(item['id'], {}).get('status') == 'FAILED':
            print('CASE_SKIPPED_FAILED', item['id'], 'saved failure is not retried', flush=True)
            continue
        try:
            if item.get('theoryId'):
                state = read(c, address(p, 'TheoryBoard'), 'get_theory', [item['theoryId']])
            else:
                state = compile_case(c, p, item, historical=False)
            if state.get('status') != 'ACTIVE' or not state.get('accepted'):
                raise RuntimeError('Live theory did not finalize as active: ' + item['id'])
            item['status'] = state['status']
            item['theoryId'] = item.get('theoryId') or read(c, address(p, 'TheoryBoard'), 'get_latest_theory', [account_for('primary').address.lower()])
            item['compiled'] = state.get('spec')
            p.setdefault('caseRuns', {}).setdefault(item['id'], {}).update({'status': 'COMPLETE', 'theoryId': item['theoryId'], 'terminal': 'LIVE_PENDING'})
            save(p)
        except Exception as error:
            mark_case_problem(p, item, error)
    update_case_completion(p)


def preflight(c, p):
    primary, late = account_for('primary'), account_for('late')
    normal_fee = fees(c)
    heavy_fee = fees(c, heavy=True)
    print('READ-ONLY PREFLIGHT', json.dumps({
        'chainId': 61999,
        'primary': {'address': primary.address, 'balanceWei': str(native_balance(c, primary.address))},
        'late': {'address': late.address, 'balanceWei': str(native_balance(c, late.address))},
        'normalFeeBudgetWei': str(normal_fee['feeValue']),
        'judgmentFeeBudgetWei': str(heavy_fee['feeValue']),
        'plannedDepositWei': str(sum(int(plan['amountWei']) for case in p.get('cases', []) for plan in case.get('stakePlan', []))),
        'authorizedDepositCapWei': str(p.get('depositCapWei', 1000)),
        'willWrite': False,
    }), flush=True)


def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if stage not in ('preflight', 'deploy', 'cases', 'live', 'all'):
        raise SystemExit('Usage: python scripts/theories.py [preflight|deploy|cases|live|all]')
    if not os.environ.get('PLOT_ARMOR_THEORY_PRIMARY_PRIVATE_KEY') or not os.environ.get('PLOT_ARMOR_THEORY_LATE_PRIVATE_KEY'):
        raise SystemExit('Set both dedicated signer keys in ignored .env. Key values are never printed.')
    p = load_proof()
    if stage in ('deploy', 'all'):
        prepare_redeployment(p)
    primary, late = account_for('primary'), account_for('late')
    if primary.address.lower() == late.address.lower():
        raise SystemExit('Primary and late leaderboard accounts must be different signers.')
    c = client(0)
    if stage == 'preflight':
        preflight(c, p)
        return
    if stage in ('deploy', 'all'):
        deploy(c, p)
    if stage in ('cases', 'all'):
        for name in NAMES:
            address(p, name)
        replay_cases(c, p)
    if stage in ('live', 'all'):
        for name in NAMES:
            address(p, name)
        compile_live(c, p)
    print('DONE', stage, 'depositsUsedWei=' + str(p.get('depositsUsedWei', '0')),
          'depositCapWei=' + str(p.get('depositCapWei', '1000')), flush=True)


if __name__ == '__main__':
    main()

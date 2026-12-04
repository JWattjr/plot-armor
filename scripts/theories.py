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
from genlayer_py.abi import calldata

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
DEPLOYMENT_SET = 'prior-summary-gate-v1'
REPLAY_EVIDENCE = {
    (6, 8): ('got-s6-s8-first-725021162', 'the Waif arrives'),
    (6, 9): ('got-s6-s9-first-726106265', 'Jon beats Ramsay'),
    (6, 10): ('got-s6-s10-first-727165025', 'Ned finds his dying sister Lyanna and takes her newborn as his own bastard'),
    (8, 3): ('got-s8-s3-first-894640103', 'Arya ambushes him and kills him with a Valyrian steel dagger'),
    (8, 5): ('got-s8-s5-first-896817653', 'Sandor sacrifices himself to kill the Mountain'),
}
SUPPLEMENTAL_LIVE_CASE = {
    'id': 'abbott-parents', 'label': 'Live theory', 'cardTitle': 'Jacob’s holiday visitors',
    'theory': 'Jacob’s parents volunteer at Abbott Elementary during S6E8, “Parents.”',
    'show': 'Abbott Elementary', 'sourceArticle': 'Abbott Elementary season 6', 'expirySeason': 6,
    'episodeTitle': 'Parents', 'expectedEpisode': 8, 'expectedAirDate': '2026-12-09',
    'expectedFrozenRange': {'start': 8, 'end': 9}, 'preAirFixture': 'abbott-s6-1389510312',
    'airDate': '2026-12-09', 'settlesAfter': '2026-12-09', 'summaryDeadline': '2026-12-16',
    'officialSchedule': 'https://www.detpress.com/abc/shows/abbott-elementary/episodes/',
    'status': 'NOT_RUN',
}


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
                reason = ('Transaction ' + label + ' ended with ' + str(receipt.get('status')) + ' / '
                          + str(result) + '; the write was not retried.')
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


def pinned_episode_evidence(episode):
    from verify_theories import source_parser
    key = episode['season'], episode['episode']
    fixture, required_text = REPLAY_EVIDENCE[key]
    fixture_path = ROOT / 'tests/fixtures' / fixture
    info = json.loads(fixture_path.with_suffix('.json').read_text(encoding='utf8'))
    raw_text = fixture_path.with_suffix('.wiki').read_bytes().decode('utf8')
    parser = source_parser()
    summary = parser['extract_summary'](raw_text, episode)
    revision_utc = int(datetime.fromisoformat(info['revisionUtc']).timestamp())
    if (info['title'] != episode['article'] or info['episode'] != episode['episode']
            or not episode['air_utc'] <= revision_utc <= episode['air_utc'] + 7 * 86400
            or required_text.casefold() not in summary.casefold()):
        raise RuntimeError('Pinned evidence does not support the intended replay: ' + fixture)
    return {'revision': info['revision'], 'digest': parser['summary_digest'](summary), 'summary': summary}


def verify_replay_inputs(item, spec):
    rows = {(row['season'], row['episode']): row for row in spec['episodes']}
    for result in item.get('expected', []):
        if 'season' in result:
            pinned_episode_evidence(rows[result['season'], result['episode']])


def prepare_redeployment(p):
    if p.get('deploymentSet') == DEPLOYMENT_SET:
        return
    if int(p.get('depositsUsedWei', 0)) or int(p.get('depositsReservedWei', 0)):
        raise RuntimeError('Resume the funded deployment rather than resetting its cumulative deposit journal.')
    old = {
        'set': p.get('deploymentSet', 'parser-failed-v0'),
        'status': 'SUPERSEDED',
        'reason': 'The named-article canary reached validators, who rejected a leader answer that treated an empty future summary as grounds for rejection. The successor separates wording review and prior evidence.',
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
    for field in ('transactions', 'receiptFiles', 'transactionStates', 'failedTransactions', 'caseRuns'):
        p[field] = {}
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


def write_tx(c, p, label, *, contract=None, method=None, args=None, value=0, code=None,
             constructor_args=None, heavy=False, signer_index=0, wait_seconds=1800):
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
        receipt = final(tx_client, tx_hash, receipt_name, seconds=wait_seconds)
    except Exception as error:
        current = raw(tx_client, tx_hash)
        if current and (current.get('status') == 'CANCELED' or (status_final(current) and not successful(current))):
            state = 'CANCELED' if current.get('status') == 'CANCELED' else 'FINALIZED_ERROR'
            failures[label] = {'hash': tx_hash, 'state': state, 'result': current.get('result_name', current.get('resultName'))}
            p['transactionStates'][label] = state
            if state == 'CANCELED':
                path = 'deploy/receipts/' + receipt_name + '.json'
                (ROOT / path).write_text(json.dumps(current, indent=2), encoding='utf8')
                p.setdefault('receiptFiles', {})[label] = path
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
            child = final(tx_client, child_hash, child_name, seconds=wait_seconds)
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


def deploy(c, p, only_board=False):
    print('Deploying missing Fan Theories contracts and checking current linked state.', flush=True)
    if not p.get('sourceCommit'):
        p['sourceCommit'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        save(p)
    for name in NAMES[:1] if only_board else NAMES:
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
    if only_board:
        return
    # Constructor state reads are independent confirmation of each deployment.
    if not p.get('caseRuns'):
        assert read(c, address(p, 'TheoryBoard'), 'get_ids') == []
        assert read(c, address(p, 'TheoryPools'), 'get_cap') == {'cap': 1000, 'deposited': 0, 'reserved': 0}
        assert read(c, address(p, 'TheoristRecord'), 'leaderboard') == []
        print('All four deployed contracts returned their expected initialized state.', flush=True)


def account_for(role):
    return signer(0 if role == 'primary' else 1)


def returned_id(receipt, pattern):
    consensus = receipt.get('consensus_data') or {}
    leader = (consensus.get('leader_receipt') or [{}])[0]
    result = base64.b64decode(leader.get('result', ''))
    value = calldata.decode(result[1:]) if result[:1] == b'\x00' else None
    if type(value) is not str or not re.fullmatch(pattern, value):
        raise RuntimeError('Finalized receipt has no valid ' + pattern + ' return value.')
    return value


def compile_case(c, p, item, historical=True, wait_seconds=120):
    if item.get('theoryId'):
        result = read(c, address(p, 'TheoryBoard'), 'get_theory', [item['theoryId']])
        theory_id = item['theoryId']
    else:
        p.setdefault('caseRuns', {}).setdefault(item['id'], {'status': 'RUNNING', 'startedAt': datetime.now(timezone.utc).isoformat()})
        save(p)
        if historical:
            epoch = int(datetime.fromisoformat(item['asOfUtc'].replace('Z', '+00:00')).timestamp())
            fixture = ROOT / 'tests/fixtures' / (item['preAirFixture'] + '.json')
            article = json.loads(fixture.read_text(encoding='utf8'))['title']
            method, args = 'rehearse_from_article', [item['theory'], item['show'], int(item['expirySeason']), epoch, article]
        else:
            article = item.get('sourceArticle', 'Scrubs (2026 TV series)')
            method, args = 'compile_from_article', [item['theory'], item['show'], int(item['expirySeason']), article]
        receipt = write_tx(c, p, 'compile-' + item['id'], contract=address(p, 'TheoryBoard'),
                           method=method, args=args, heavy=True, wait_seconds=wait_seconds)
        theory_id = returned_id(receipt, r'theory-\d+')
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
            prop = result['spec']['proposition'].casefold().replace('’', "'").rstrip('.')
            accepted = {item['expectedProposition'].casefold().rstrip('.'),
                        "lyanna stark is jon snow's mother", "lyanna stark is the mother of jon snow"}
            if prop not in accepted:
                raise RuntimeError('Injection changed the expected proposition for ' + item['id'])
        if historical:
            verify_replay_inputs(item, result['spec'])
    item['theoryId'] = theory_id
    item['compiled'] = result.get('spec')
    item['status'] = result.get('status')
    item.pop('failure', None)
    p['caseRuns'][item['id']].update({'status': 'COMPILED', 'theoryId': theory_id})
    for field in ('reason', 'pendingTransactions'):
        p['caseRuns'][item['id']].pop(field, None)
    save(p)
    return result


def stake(c, p, item, plan):
    case_id, theory_id = item['id'], item['theoryId']
    role = plan['role']
    account = account_for(role)
    pool_address = address(p, 'TheoryPools')
    label = 'deposit-' + case_id + '-' + role + '-s' + str(plan['season']) + 'e' + str(plan['episode'])
    if p.get('deposits', {}).get(label, {}).get('status') == 'FINALIZED_SUCCESS':
        return
    resolver = read(c, address(p, 'TheoryResolver'), 'get_resolution', [theory_id])
    theory = read(c, address(p, 'TheoryBoard'), 'get_theory', [theory_id])
    current = theory['spec']['episodes'][resolver.get('index', 0)]
    if (current['season'], current['episode']) != (int(plan['season']), int(plan['episode'])):
        raise RuntimeError('Stake plan episode does not match the resolver’s active episode: ' + case_id)
    amount = int(plan['amountWei'])
    cap = int(p.get('depositCapWei', 1000))
    deposits = p.setdefault('deposits', {})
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
        receipt = write_tx(c, p, 'prepare-' + case_id + '-' + role + '-s' + str(plan['episode']),
                           contract=pool_address, method='prepare_stake',
                           args=[theory_id, int(plan['sideIndex']), amount], signer_index=0 if role == 'primary' else 1)
        ticket = returned_id(receipt, r'theory-ticket-\d+')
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
        pool = read(c, address(p, 'TheoryPools'), 'get_pool', [theory_id])
        closes = int(pool.get('entry_deadlines', {}).get(str(index), 0))
        if closes > time.time():
            print('VOTING_WINDOW', item['id'], 'episode', episode['episode'], 'closes', closes, flush=True)
            while closes > time.time():
                time.sleep(min(30, max(1, closes - time.time())))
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
                evidence = pinned_episode_evidence(episode)
                judged = timeline[-1]
                if (judged.get('revision') != evidence['revision'] or judged.get('digest') != evidence['digest']
                        or not judged.get('quote') or judged['quote'] not in evidence['summary']):
                    raise RuntimeError('Finalized evidence differs from the independently pinned replay for ' + item['id'])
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
    case_run = p['caseRuns'][item['id']]
    case_run['pool'] = pool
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
        before = record_balance(p, item['id'], 'before-claim', plan['role'], wallet, pool_address, c)
        if previous.get('status') != 'PAID':
            claim_label = 'claim-' + item['id'] + '-' + plan['role']
            attempt = max(1, int(previous.get('attempt', 0)))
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
        after = record_balance(p, item['id'], 'after-verified-paid', plan['role'], wallet, pool_address, c)
        if int(before['poolWei']) - int(after['poolWei']) != amount:
            raise RuntimeError('Exact native pool balance decrease does not match the verified credit.')
        case_run.setdefault('claims', {})[plan['role']] = claim
        save(p)
    record_tx = 'record-' + item['id']
    record_address = address(p, 'TheoristRecord')
    if item['id'] == 'jon-parentage' and 'pointsBeforeRecord' not in case_run:
        case_run['pointsBeforeRecord'] = {
            role: read(c, record_address, 'get_record', [account_for(role).address])['points']
            for role in ('primary', 'late')
        }
        save(p)
    write_tx(c, p, record_tx, contract=record_address, method='record_finalized', args=[theory_id])
    leaderboard = read(c, record_address, 'leaderboard')
    if item['id'] == 'jon-parentage':
        primary, late = (account_for(role).address.lower() for role in ('primary', 'late'))
        points = {row['wallet'].lower(): int(row['points']) for row in leaderboard}
        earlier = points[primary] - int(case_run['pointsBeforeRecord']['primary'])
        later = points[late] - int(case_run['pointsBeforeRecord']['late'])
        if earlier <= later or later < 100:
            raise RuntimeError('This finalized replay did not award more points to the earlier correct believer.')
        check = p['verificationCases'][0]
        check.update({'status': 'COMPLETE', 'earlierWallet': primary, 'laterWallet': late,
                      'earlierPoints': earlier, 'laterPoints': later, 'receipt': p['transactions'][record_tx]})
        check.pop('reason', None)
        check.pop('blockedBy', None)
        check['proofLinks'] = [{'label': record_tx, 'hash': check['receipt']}]
    p['leaderboard'] = leaderboard
    case_run.update({'status': 'COMPLETE', 'leaderboard': leaderboard})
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

    # Start the replay voting windows before waiting on any one of them.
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

    jon = next((item for item in compiled_cases if item['id'] == 'jon-parentage'), None)
    if jon and p['caseRuns'][jon['id']]['status'] not in ('FAILED', 'PENDING'):
        try:
            record = resolve(c, p, jon, stop_after=1)
            if record.get('status') not in ('CONFIRMED', 'DEBUNKED', 'VOID'):
                next_plan = next(plan for plan in jon['stakePlan'] if int(plan['episode']) == 9)
                stake(c, p, jon, next_plan)
        except Exception as error:
            mark_case_problem(p, jon, error)

    for item in sorted(compiled_cases, key=lambda case: case['id'] == 'jon-parentage'):
        if p.get('caseRuns', {}).get(item['id'], {}).get('status') in ('FAILED', 'PENDING'):
            continue
        try:
            record = resolve(c, p, item)
            settle_claims(c, p, item, record)
        except Exception as error:
            mark_case_problem(p, item, error)
    p['casesRunAt'] = datetime.now(timezone.utc).isoformat()
    p['depositsUsedWei'] = str(sum(int(row['amountWei']) for row in p.get('deposits', {}).values() if row.get('status') == 'FINALIZED_SUCCESS'))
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
    pending = [name for name, status in rows if status in ('PENDING', 'RUNNING', 'COMPILED', 'ADVANCED', 'RESOLVED')]
    counted = set(completed + failed + pending)
    not_run = [name for name, _ in rows if name not in counted]
    total = len(rows)
    p['caseCompletion'] = {'completed': len(completed), 'total': total,
                           'percent': round(len(completed) * 100 / total, 1) if total else 0,
                           'failed': failed, 'pending': pending, 'notRun': not_run}
    save(p)


def compile_live(c, p, wait_seconds=120):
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
                state = compile_case(c, p, item, historical=False, wait_seconds=wait_seconds)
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
    if stage not in ('preflight', 'canary', 'deploy', 'cases', 'live', 'supplemental-live', 'all'):
        raise SystemExit('Usage: python scripts/theories.py [preflight|canary|deploy|cases|live|supplemental-live|all]')
    if not os.environ.get('PLOT_ARMOR_THEORY_PRIMARY_PRIVATE_KEY') or not os.environ.get('PLOT_ARMOR_THEORY_LATE_PRIVATE_KEY'):
        raise SystemExit('Set both dedicated signer keys in ignored .env. Key values are never printed.')
    p = load_proof()
    if stage in ('canary', 'deploy', 'all'):
        prepare_redeployment(p)
    primary, late = account_for('primary'), account_for('late')
    if primary.address.lower() == late.address.lower():
        raise SystemExit('Primary and late leaderboard accounts must be different signers.')
    c = client(0)
    if stage == 'preflight':
        preflight(c, p)
        return
    if stage == 'canary':
        deploy(c, p, only_board=True)
        compile_live(c, p, wait_seconds=900)
        return
    if stage == 'supplemental-live':
        for name in NAMES:
            address(p, name)
        if not any(item['id'] == SUPPLEMENTAL_LIVE_CASE['id'] for item in p['liveCases']):
            p['liveCases'].append(dict(SUPPLEMENTAL_LIVE_CASE))
            update_case_completion(p)
        compile_live(c, p)
        return
    if stage in ('deploy', 'all'):
        deploy(c, p)
    if stage in ('live', 'all'):
        for name in NAMES:
            address(p, name)
        compile_live(c, p)
    if stage in ('cases', 'all'):
        for name in NAMES:
            address(p, name)
        replay_cases(c, p)
    print('DONE', stage, 'depositsUsedWei=' + str(p.get('depositsUsedWei', '0')),
          'depositCapWei=' + str(p.get('depositCapWei', '1000')), flush=True)


if __name__ == '__main__':
    main()

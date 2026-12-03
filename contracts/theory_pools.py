# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
"""Deterministic BELIEVE/DOUBT pools with a hard 1,000-wei demo cap."""
import base64
import json
import re
from datetime import datetime
from genlayer.py import calldata
from genlayer import *

MAX_DEPOSITS = 1000


def now():
    return int(datetime.fromisoformat(str(gl.message_raw['datetime']).replace('Z', '+00:00')).timestamp())


def require(ok, message):
    if not ok:
        raise gl.vm.UserError('[EXPECTED] ' + message)


def allocation(pool):
    winner = pool['winner']
    refund = pool['status'] == 'VOID' or winner is None or pool['sides'][winner] == 0
    payouts, prefix = {}, 0
    winners = pool['sides'][winner] if not refund else 0
    for key in sorted(pool['entries']):
        entry = pool['entries'][key]
        if refund:
            share = entry['amount']
        elif entry['side'] == winner:
            share = pool['total'] * (prefix + entry['amount']) // winners - pool['total'] * prefix // winners
            prefix += entry['amount']
        else:
            share = 0
        payouts[entry['wallet']] = payouts.get(entry['wallet'], 0) + share
    return payouts


def receipt(tx_hash):
    require(re.fullmatch(r'0x[0-9a-fA-F]{64}', tx_hash) is not None, 'transaction hash required')
    response = gl.nondet.web.post('https://studio.genlayer.com/api', body=json.dumps({'jsonrpc': '2.0', 'id': 1,
        'method': 'eth_getTransactionByHash', 'params': [tx_hash]}).encode(),
        headers={'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0 PlotArmor/1.0'})
    require(response.status == 200, 'receipt unavailable; retry verification')
    data = json.loads(response.body.decode())
    require(not data.get('error') and type(data.get('result')) is dict, 'receipt unavailable; retry verification')
    return data['result']


def transfer_result(parent, child, contract, wallet, key, attempt, amount):
    require(parent.get('status') == 'FINALIZED' and child.get('status') == 'FINALIZED', 'transfer pending; verify later')
    require(str(parent.get('to_address', '')).lower() == contract and str(parent.get('from_address', '')).lower() == wallet, 'wrong claim parent')
    leader = (parent.get('consensus_data') or {}).get('leader_receipt') or [{}]
    require(leader[0].get('execution_result') == 'SUCCESS', 'claim parent failed')
    encoded = parent.get('data', {}).get('calldata')
    require(type(encoded) is str, 'claim calldata unavailable')
    decoded = calldata.decode(base64.b64decode(encoded))
    require(decoded == {'method': 'claim', 'args': [key, attempt]}, 'wrong claim key or attempt')
    require(child.get('hash') in parent.get('triggered_transactions', []) and child.get('triggered_by') == parent.get('hash'), 'unrelated native child')
    require(str(child.get('from_address', '')).lower() == contract and str(child.get('to_address', '')).lower() == wallet and int(child.get('value', 0)) == amount, 'wrong native transfer')
    require(child.get('type') == 0 and child.get('consensus_data') is None and child.get('triggered_on') == 'finalized', 'not a native finality transfer')
    require(type(child.get('value_credited')) is bool, 'native credit unknown; retry verification')
    return child['value_credited']


@gl.evm.contract_interface
class Recipient:
    class View:
        pass
    class Write:
        pass


class TheoryPools(gl.Contract):
    board: Address
    resolver: Address
    records: TreeMap[str, str]
    tickets: TreeMap[str, str]
    claims: TreeMap[str, str]
    credits: TreeMap[str, u256]
    recovered: TreeMap[str, bool]
    latest_ticket: TreeMap[str, str]
    counter: u256
    deposited_total: u256
    reserved_total: u256

    def __init__(self, board: str, resolver: str):
        require(int(gl.message.chain_id) == 61999, 'StudioNet 61999 only')
        self.board = Address(board)
        self.resolver = Address(resolver)
        self.counter = u256(0)
        self.deposited_total = u256(0)
        self.reserved_total = u256(0)

    @gl.public.write
    def prepare_stake(self, theory_id: str, side: int, amount: int) -> str:
        theory = json.loads(gl.get_contract_at(self.board).view().get_theory(theory_id))
        require(theory.get('status') == 'ACTIVE' and theory.get('accepted'), 'finalized active theory required')
        require(type(side) is int and side in (0, 1), 'choose BELIEVE (0) or DOUBT (1)')
        require(type(amount) is int and amount > 0 and amount <= MAX_DEPOSITS, 'stake must fit the authorized 1,000-wei cap')
        result = json.loads(gl.get_contract_at(self.resolver).view().get_resolution(theory_id))
        index = int(result.get('index', 0))
        episodes = theory['spec']['episodes']
        require(index < len(episodes), 'theory has expired')
        episode = episodes[index]
        rehearsal = bool(theory['spec']['historical_replay'])
        record = json.loads(self.records.get(theory_id, '{}'))
        if not record:
            record = {'id': theory_id, 'status': 'OPEN', 'spec_hash': theory['spec_hash'], 'entries': {},
                      'sides': [0, 0], 'total': 0, 'payouts': {}, 'winner': None,
                      'mode': 'REPLAY' if theory['spec']['historical_replay'] else 'LIVE',
                      'terminal': None, 'claim_deadline': 0, 'entry_deadlines': {}}
        if 'entry_deadlines' not in record:
            record['entry_deadlines'] = {}
        index_key = str(index)
        if index_key not in record['entry_deadlines']:
            record['entry_deadlines'][index_key] = now() + 1800 if rehearsal else episode['air_utc'] - 3600
        deadline = record['entry_deadlines'][index_key]
        require(now() < deadline, 'entries closed for this episode')
        record['entry_deadline'] = deadline
        require(record['status'] == 'OPEN', 'pool is closed')
        wallet = str(gl.message.sender_address).lower()
        entry_key = wallet + ':' + str(index)
        require(entry_key not in record['entries'], 'one stake per wallet per episode')
        require(int(self.deposited_total) + int(self.reserved_total) + amount <= MAX_DEPOSITS, 'authorized deposit cap reached; no deposit sent')
        self.reserved_total = u256(int(self.reserved_total) + amount)
        self.counter = u256(int(self.counter) + 1)
        ticket = 'theory-ticket-' + str(self.counter)
        self.tickets[ticket] = json.dumps({'theory': theory_id, 'wallet': wallet, 'episode_index': index,
            'episode': episode['episode'], 'side': side, 'amount': amount, 'expires': min(now() + 1800, deadline),
            'reserved': True, 'used': False})
        self.latest_ticket[wallet] = ticket
        self.records[theory_id] = json.dumps(record)
        return ticket

    @gl.public.write
    def expire_ticket(self, ticket: str) -> None:
        data = json.loads(self.tickets.get(ticket, '{}'))
        require(data and data['reserved'] and now() >= data['expires'], 'ticket is not expired')
        data['reserved'] = False
        self.reserved_total = u256(int(self.reserved_total) - data['amount'])
        self.tickets[ticket] = json.dumps(data)

    @gl.public.write.payable
    def deposit(self, ticket: str) -> str:
        wallet = str(gl.message.sender_address).lower()
        amount = int(gl.message.value)
        data = json.loads(self.tickets.get(ticket, '{}'))
        record = json.loads(self.records.get(data.get('theory', ''), '{}'))
        valid = bool(data and record and data['wallet'] == wallet and data['reserved'] and not data['used']
                     and amount == data['amount'] and now() < data['expires'] and record['status'] == 'OPEN')
        if not valid:
            self.credits[wallet] = u256(int(self.credits.get(wallet, u256(0))) + amount)
            if data.get('reserved'):
                self.reserved_total = u256(int(self.reserved_total) - data['amount'])
                data['reserved'] = False
                self.tickets[ticket] = json.dumps(data)
            return 'REFUND_CREDIT'
        require(int(self.deposited_total) + amount <= MAX_DEPOSITS, 'deposit cap reached')
        entry_key = wallet + ':' + str(data['episode_index'])
        if entry_key in record['entries']:
            self.credits[wallet] = u256(int(self.credits.get(wallet, u256(0))) + amount)
            self.reserved_total = u256(int(self.reserved_total) - data['amount'])
            data['reserved'] = False
            self.tickets[ticket] = json.dumps(data)
            return 'REFUND_CREDIT'
        data['used'] = True
        data['reserved'] = False
        record['entries'][entry_key] = {'wallet': wallet, 'episode_index': data['episode_index'],
            'episode': data['episode'], 'side': data['side'], 'amount': amount}
        record['sides'][data['side']] += amount
        record['total'] += amount
        self.deposited_total = u256(int(self.deposited_total) + amount)
        self.reserved_total = u256(int(self.reserved_total) - amount)
        self.records[data['theory']] = json.dumps(record)
        self.tickets[ticket] = json.dumps(data)
        return 'STAKED'

    @gl.public.write
    def settle(self, theory_id: str) -> None:
        record = json.loads(self.records.get(theory_id, '{}'))
        require(record and record['status'] == 'OPEN', 'open theory pool required')
        theory = json.loads(gl.get_contract_at(self.board).view().get_theory(theory_id))
        result = json.loads(gl.get_contract_at(self.resolver).view().get_resolution(theory_id))
        if result.get('status') in ('CONFIRMED', 'DEBUNKED', 'VOID'):
            require(theory.get('status') == 'ACTIVE', 'theory must remain finalized and active')
            record['terminal'] = result['status']
            record['winner'] = 0 if result['status'] == 'CONFIRMED' else 1 if result['status'] == 'DEBUNKED' else None
            record['resolution_index'] = max(0, len(result.get('timeline', [])) - 1)
        else:
            episodes = theory.get('spec', {}).get('episodes', [])
            expiry = episodes[-1]['air_utc'] + 14 * 86400 if episodes else now()
            require(now() >= expiry, 'result is still pending before the expiry deadline')
            record['terminal'] = 'VOID'
            record['winner'] = None
            record['resolution_index'] = len(episodes)
        latest_close = max([int(value) for value in record.get('entry_deadlines', {}).values()] or [0])
        require(now() >= latest_close or now() >= theory['spec']['episodes'][-1]['air_utc'] + 14 * 86400, 'latest episode entries remain open')
        record['payouts'] = allocation({'status': record['terminal'], 'winner': record['winner'], 'sides': record['sides'], 'total': record['total'], 'entries': record['entries']})
        record['status'] = 'PENDING_FINALITY'
        record['requested_at'] = now()
        record['finality_deadline'] = now() + 1800
        self.records[theory_id] = json.dumps(record)
        gl.get_contract_at(gl.message.contract_address).emit(on='finalized').finalize_pool(theory_id)

    @gl.public.write
    def finalize_pool(self, theory_id: str) -> None:
        require(gl.message.sender_address == gl.message.contract_address, 'self finality callback only')
        record = json.loads(self.records.get(theory_id, '{}'))
        if record.get('status') == 'PENDING_FINALITY':
            if now() > record['finality_deadline']:
                record['status'] = 'VOID'
                record['winner'] = None
                record['terminal'] = 'VOID'
                record['payouts'] = allocation({'status': 'VOID', 'winner': None, 'sides': record['sides'], 'total': record['total'], 'entries': record['entries']})
            else:
                record['status'] = 'SETTLED'
            self.records[theory_id] = json.dumps(record)

    @gl.public.write
    def claim(self, key: str, attempt: int) -> None:
        wallet = str(gl.message.sender_address).lower()
        claim_key = key + ':' + wallet
        previous = json.loads(self.claims.get(claim_key, '{}'))
        new_credit = key == 'credits' and int(self.credits.get(wallet, u256(0))) > 0 and previous.get('status') == 'PAID'
        require(not previous or previous['status'] == 'FAILED' or new_credit, 'claim already paid or transfer pending')
        require(attempt == (previous['attempt'] + 1 if previous else 1), 'wrong attempt')
        if previous and previous['status'] == 'FAILED':
            amount = previous['amount']
        elif key == 'credits':
            amount = int(self.credits.get(wallet, u256(0)))
            self.credits[wallet] = u256(0)
        else:
            record = json.loads(self.records.get(key, '{}'))
            require(record.get('status') == 'SETTLED' or record.get('status') == 'VOID', 'pool is not finalized')
            amount = int(record['payouts'].get(wallet, 0))
        require(amount > 0 and int(self.balance) >= amount, 'no claim or insufficient native balance')
        self.claims[claim_key] = json.dumps({'status': 'PENDING', 'attempt': attempt, 'amount': amount,
            'requested_at': now(), 'deadline': now() + 1800})
        Recipient(Address(wallet)).emit_transfer(value=u256(amount), on='finalized')

    @gl.public.write
    def verify_claim(self, key: str, wallet: str, attempt: int, parent_hash: str, child_hash: str) -> None:
        wallet = wallet.lower()
        claim_key = key + ':' + wallet
        claim = json.loads(self.claims.get(claim_key, '{}'))
        require(claim.get('status') == 'PENDING' and claim['attempt'] == attempt, 'matching pending claim required')
        contract = str(gl.message.contract_address).lower()
        def verify():
            return transfer_result(receipt(parent_hash), receipt(child_hash), contract, wallet, key, attempt, claim['amount'])
        paid = gl.eq_principle.strict_eq(verify)
        claim.update({'status': 'PAID' if paid else 'FAILED', 'parent': parent_hash, 'child': child_hash, 'verified_at': now()})
        self.claims[claim_key] = json.dumps(claim)

    @gl.public.write
    def recover_failed_deposit(self, tx_hash: str) -> None:
        require(not self.recovered.get(tx_hash, False), 'receipt already recovered')
        wallet = str(gl.message.sender_address).lower()
        contract = str(gl.message.contract_address).lower()
        def verify():
            raw = receipt(tx_hash)
            require(raw.get('status') == 'FINALIZED' and raw.get('value_credited') is True, 'not a finalized credited deposit')
            require(str(raw.get('from_address', '')).lower() == wallet and str(raw.get('to_address', '')).lower() == contract, 'wrong deposit wallet')
            leader = (raw.get('consensus_data') or {}).get('leader_receipt') or [{}]
            require(leader[0].get('execution_result') not in (None, 'SUCCESS'), 'only failed deposits are recoverable')
            return int(raw.get('value', 0))
        amount = gl.eq_principle.strict_eq(verify)
        require(amount > 0, 'no deposited value')
        self.recovered[tx_hash] = True
        self.credits[wallet] = u256(int(self.credits.get(wallet, u256(0))) + amount)

    @gl.public.view
    def get_pool(self, theory_id: str) -> str:
        return self.records.get(theory_id, '{}')

    @gl.public.view
    def get_ticket(self, ticket: str) -> str:
        return self.tickets.get(ticket, '{}')

    @gl.public.view
    def get_account(self, theory_id: str, wallet: str) -> str:
        wallet = wallet.lower()
        claim = json.loads(self.claims.get(theory_id + ':' + wallet, '{}'))
        return json.dumps({'credit': str(self.credits.get(wallet, u256(0))), 'claim': claim})

    @gl.public.view
    def get_cap(self) -> str:
        return json.dumps({'cap': MAX_DEPOSITS, 'deposited': int(self.deposited_total), 'reserved': int(self.reserved_total)})

    @gl.public.view
    def get_latest_ticket(self, wallet: str) -> str:
        return self.latest_ticket.get(wallet.lower(), '')

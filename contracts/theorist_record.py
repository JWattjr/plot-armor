# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
"""Deterministic called-it-first scores, derived from finalized state only."""
import json
from genlayer import *

BASE_POINTS = 100


def require(ok, message):
    if not ok:
        raise gl.vm.UserError('[EXPECTED] ' + message)


class TheoristRecord(gl.Contract):
    board: Address
    resolver: Address
    pools: Address
    scores_json: str
    processed: TreeMap[str, bool]

    def __init__(self, board: str, resolver: str, pools: str):
        require(int(gl.message.chain_id) == 61999, 'StudioNet 61999 only')
        self.board = Address(board)
        self.resolver = Address(resolver)
        self.pools = Address(pools)
        self.scores_json = '{}'

    @gl.public.write
    def record_finalized(self, theory_id: str) -> None:
        require(not self.processed.get(theory_id, False), 'finalized theory already scored')
        theory = json.loads(gl.get_contract_at(self.board).view().get_theory(theory_id))
        result = json.loads(gl.get_contract_at(self.resolver).view().get_resolution(theory_id))
        pool = json.loads(gl.get_contract_at(self.pools).view().get_pool(theory_id))
        require(theory.get('status') == 'ACTIVE' and result.get('status') in ('CONFIRMED', 'DEBUNKED', 'VOID'), 'finalized theory result required')
        require(pool.get('status') in ('SETTLED', 'VOID'), 'finalized pool result required')
        # VOID returns stakes but never awards competitive points.
        if result['status'] != 'VOID' and pool.get('status') == 'SETTLED' and pool.get('terminal') == result['status']:
            winning_side = 0 if result['status'] == 'CONFIRMED' else 1
            resolved_at = max(0, len(result.get('timeline', [])) - 1)
            scores = json.loads(self.scores_json or '{}')
            earned = {}
            for entry in pool.get('entries', {}).values():
                if entry['side'] != winning_side:
                    continue
                wallet = entry['wallet'].lower()
                episodes_early = max(0, resolved_at - int(entry['episode_index']))
                points = BASE_POINTS + episodes_early
                aggregate = earned.setdefault(wallet, {'points': 0, 'episodes_called_early': 0})
                aggregate['points'] += points
                aggregate['episodes_called_early'] += episodes_early
            for wallet, aggregate in earned.items():
                row = scores.get(wallet, {'wallet': wallet, 'points': 0, 'correct_theories': 0, 'episodes_called_early': 0})
                row['points'] += aggregate['points']
                row['correct_theories'] += 1
                row['episodes_called_early'] += aggregate['episodes_called_early']
                scores[wallet] = row
            self.scores_json = json.dumps(scores, sort_keys=True)
        self.processed[theory_id] = True

    @gl.public.view
    def get_record(self, wallet: str) -> str:
        return json.dumps(json.loads(self.scores_json or '{}').get(wallet.lower(),
            {'wallet': wallet.lower(), 'points': 0, 'correct_theories': 0, 'episodes_called_early': 0}))

    @gl.public.view
    def leaderboard(self) -> str:
        rows = list(json.loads(self.scores_json or '{}').values())
        rows.sort(key=lambda row: (-row['points'], row['wallet']))
        return json.dumps(rows[:100])

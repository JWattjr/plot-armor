"""Verify retained parent links against the child's current finalized receipt."""
import json
from pathlib import Path


def linked_child(parent, child, saved_parent: Path):
    parent_hash = parent['hash']
    child_hash = child['hash']
    if child.get('triggered_by') != parent_hash:
        return False
    children = parent.get('triggered_transactions') or []
    if children:
        return child_hash in children
    if not saved_parent.is_file():
        return False
    archived = json.loads(saved_parent.read_text(encoding='utf8'))
    return (archived.get('status') == 'FINALIZED' and archived.get('hash') == parent_hash
            and child_hash in (archived.get('triggered_transactions') or []))

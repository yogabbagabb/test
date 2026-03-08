from dataclasses import dataclass
from typing import List, Set

@dataclass
class Shard:
    id: str
    start: int
    end: int

@dataclass
class Violation:
    range_start: int
    range_end: int
    offending_shard_ids: List[str]

def find_overlap_violations(shards: List[Shard], limit: int) -> List[Violation]:
    events = []
    for s in shards:
        events.append((s.start, 0, s.id))
        events.append((s.end, 1, s.id))
    
    events.sort()
    
    violations = []
    active_shards = set()
    last_pos = None
    
    for pos, type, shard_id in events:
        if last_pos is not None and len(active_shards) > limit and pos >= last_pos:
            violations.append(Violation(
                range_start=last_pos,
                range_end=pos,
                offending_shard_ids=list(active_shards)
            ))
        
        if type == 0:
            active_shards.add(shard_id)
        else:
            active_shards.remove(shard_id)
            
        last_pos = pos
        
    return violations
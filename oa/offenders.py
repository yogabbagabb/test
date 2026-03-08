from dataclasses import astuple, dataclass
from operator import attrgetter


@dataclass
class Shard:
    id: str
    start: int
    end: int


@dataclass
class Violation:
    range_start: int
    range_end: int
    offending_shard_ids: list[str]


def find_overlap_violations(shards: list[Shard], limit: int) -> list[Violation]:
    shards.sort(key=attrgetter("start"))
    events = []

    for shard in shards:
        id, start, end = astuple(shard)
        events.append((start, 0, id))
        events.append((end, 1, id))

    events.sort()

    violations = []
    active_shards = set()
    last_pos = events[0][0]
    for pos, type, id in events:
        if len(active_shards) > limit and pos >= last_pos:
            violations.append(
                Violation(
                    last_pos, pos, list(active_shards)
                )
            )
        if type == 0:
            active_shards.add(id)
        elif type == 1:
            active_shards.remove(id)

        last_pos = pos

    return violations

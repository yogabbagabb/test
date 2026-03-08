from heapq import heapify, heappop, heappush


def rebalance_shards(limit: int, shards: list[tuple[str, int, int]]) -> list[tuple[str, int, int]]:

    pq = [
        (s[1], s[0], s[2]) for
        s in shards
    ]
    heapify(pq)

    active_shards = []

    valid_shards = []

    while pq:
        
        start, id, end = heappop(pq)
        
        while active_shards and active_shards[0][0] < start:
            heappop(active_shards)

        if len(active_shards) < limit:
            heappush(active_shards, (end, id))
            valid_shards.append([start, id, end])
        else:
            earliest_active_end = active_shards[0][0]
            new_start = earliest_active_end + 1
            if new_start <= end:
                heappush(pq, (new_start, id, end))
    
    if len(valid_shards) == 0:
        return []

    print(valid_shards)
    # Part 2: Fill in the gaps
    left_most_key = min(s[1] for s in shards)
    right_most_key = max(s[2] for s in shards)

    if valid_shards[0][0] > left_most_key:
        valid_shards[0][0] = left_most_key

    furthest_of_left_shards = None
    further_end = left_most_key - 1

    for shard in valid_shards:
        start, id, end = shard

        if furthest_of_left_shards and furthest_of_left_shards[2] < start:
            furthest_of_left_shards[2] = start - 1

        if not furthest_of_left_shards or further_end < end:
            furthest_of_left_shards = shard
            further_end = end

    if furthest_of_left_shards and furthest_of_left_shards[2] < right_most_key:
        furthest_of_left_shards[2] = right_most_key

    print(valid_shards)
    return [
        (s[1], s[0], s[2]) for s in valid_shards
    ]
            


            

        
if __name__ == "__main__":
    rebalance_shards(1, [('A', 0, 100), ('B', 80, 180), ('C', 200, 300)])
    

def get_vulnerable_bacteria(
    n: int, m: int, vulnerable_bacteria: list[int], toxic_bacteria: list[int]
) -> int:
    closest_enemy_to_left = [0] * (n+1)
    for vb, tb in zip(vulnerable_bacteria, toxic_bacteria, strict=True):
        min_enemy, max_enemy = min(vb, tb), max(vb, tb)
        closest_enemy_to_left[max_enemy] = max(closest_enemy_to_left[max_enemy], min_enemy)

    current_left = 1
    total = 0
    for right in range(1, n+1):
        current_left = max(current_left, closest_enemy_to_left[right] + 1)
        total += right - current_left + 1
    return total

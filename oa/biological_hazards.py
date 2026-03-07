def get_all_contiguous_sets(n: int) -> list[set]:
    contiguous_sets = []
    for i in range(1, n + 1):
        for j in range(i, n + 1):
            contiguous_sets.append(set(range(i, j + 1)))
    return contiguous_sets


def get_vulnerable_bacteria(
    n: int, m: int, vulnerable_bacteria: list[int], toxic_bacteria: list[int]
) -> int:
    poisonous_pairs = [{vb, tb} for vb, tb in zip(vulnerable_bacteria, toxic_bacteria, strict=True)]
    contiguous_sets = get_all_contiguous_sets(n)
    print(contiguous_sets)
    print(poisonous_pairs)
    return len(
        list(
            filter(
                lambda contig_set: not any(pp <= contig_set for pp in poisonous_pairs),
                contiguous_sets,
            )
        )
    )

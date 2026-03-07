def get_total_duration(input_str: str) -> int:
    return len(input_str.split(" ")) - 1


def get_note_duration(input_arr: list[str], idx: int) -> int:
    assert input_arr and len(input_arr) >= 2, "Trivial array"
    assert not input_arr[0].isnumeric(), "should be instrument name"
    assert input_arr[1].isnumeric(), "should be 0/1"

    if input_arr[idx] == "0":
        return 0

    n = len(input_arr)

    second_idx = idx + 1
    while second_idx < n and input_arr[second_idx] != "1":
        second_idx += 1

    return second_idx - idx


PAD = "*"


def _get_padded_repr(input: str) -> list[str]:
    assert input and len(input) > 0, "trivial string"
    total_duration = get_total_duration(input)

    processed_notes = []
    beats = input.split(" ")
    instrument_name = beats[0]

    n, idx = len(beats), 1

    while idx < n:
        duration = get_note_duration(beats, idx)

        if duration == 0:
            idx += 1
            processed_notes.append(PAD)

        else:
            note = f"{instrument_name}:{total_duration // duration}"
            processed_notes.append(note)
            for _ in range(duration - 1):
                processed_notes.append(PAD)
            new_idx = idx + duration
            idx = new_idx
    return processed_notes


def get_single_instrument_beat(input: str) -> str:
    processed_notes = _get_padded_repr(input)
    return ["".join(p.split(":")) for p in processed_notes if p != PAD]


def process_multiple_beats(inputs: list[str]) -> str:
    beats = [_get_padded_repr(i) for i in inputs]
    processed = []

    for all_instrument_beats in list(zip(*beats, strict=True)):
        filtered = ["".join(p.split(":")) for p in all_instrument_beats if p != PAD]
        if filtered:
            processed.append(" ".join(sorted(filtered)))

    return " ".join(processed)


def process_multiple_beats_alphabetical(inputs: list[str]) -> str:
    from collections import defaultdict

    beats = [_get_padded_repr(i) for i in inputs]
    processed = []

    for all_instrument_beats in list(zip(*beats, strict=True)):
        m = defaultdict(list)
        for p in all_instrument_beats:
            if p != PAD:
                instrument_name, beat = p.split(":")
                m[int(beat)].append(instrument_name)

        groupings = []

        sorted_items = sorted(m.items(), key=lambda i: i[0])
        for beat, instruments in sorted_items:
            if len(instruments) > 1:
                instruments = sorted(instruments)
                groupings.append(f"[{','.join(instruments)}]{beat}")
            else:
                groupings.append(f"{instruments[0]}{beat}")

        if groupings:
            processed.append(" ".join(groupings))

    return " ".join(processed)


if __name__ == "__main__":
    print(process_multiple_beats_alphabetical(["a 1 0 1 1", "b 0 0 1 1"]))

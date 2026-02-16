class CanonicalTrack:

    padding: str = "PAD"

    @classmethod
    def get_note(cls, instrument: str, total_duration: int, note_duration: int):
        return f"{instrument}{total_duration // note_duration}"

    def __init__(self, track: str):
        self.track = track
        instrument, *beats = track.split()
        total = len(beats)
        hits = [i for i, b in enumerate(beats) if b == "1"]

        notes = [self.padding] * hits[0] if hits else []
        for i, start in enumerate(hits):
            duration = (hits[i + 1] - start) if i + 1 < len(hits) else (total - start)
            notes.append(self.get_note(instrument, total, duration))
            notes += [self.padding] * (duration - 1)
        self.notes = notes


def parse_rhythm(tracks):
    notes = []
    for beat in zip(*[CanonicalTrack(track).notes for track in tracks], strict=True):
        notes.append(sorted(filter(lambda note: note != CanonicalTrack.padding, beat)))
    print(notes)
    return " ".join([single_note for one_beat in notes for single_note in one_beat])


# Test
inputs = ["a 1 0 1 1", "b 0 0 1 0"]
print(parse_rhythm(inputs))
# Should print: "a2 a4 b2 a4"

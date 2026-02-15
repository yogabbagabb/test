class CanonicalTrack:

    padding: str = "PAD"

    @classmethod
    def get_note(cls, instrument: str, total_duration: int, note_duration: int):
        return f"{instrument}{total_duration // note_duration}"

    def __init__(self, track: str):
        self.track = track
        array = track.split(" ")
        instrument, beats = array[0], array[1:]

        total_duration = len(beats)
        notes = []

        f_idx, s_idx = 0, 1
        while s_idx < total_duration:
            while s_idx < total_duration and beats[f_idx] == "0":
                f_idx += 1
                s_idx += 1
                notes.append(self.padding)
            while s_idx < total_duration and beats[s_idx] == "0":
                s_idx += 1

            notes.append(self.get_note(instrument, total_duration, s_idx - f_idx))
            for _ in range(s_idx - f_idx - 1):
                notes.append(self.padding)
            f_idx = s_idx
            s_idx += 1

            if f_idx == total_duration - 1:
                notes.append(self.get_note(instrument, total_duration, 1))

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

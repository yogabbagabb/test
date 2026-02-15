
from beats import CanonicalTrack, parse_rhythm

# print(CanonicalTrack("kick 1 0 0 0 1 0 0 0").notes)
# print(CanonicalTrack("hat 1 1 1 1 1 1 1 1").notes)
print(parse_rhythm(["kick 1 0 0 0 1 0 0 0", "hat 1 1 1 1 1 1 1 1"]))

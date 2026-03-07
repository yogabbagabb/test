from dataclasses import dataclass, replace
from functools import total_ordering


@dataclass(frozen=True)
class Functionality:
    name: str

@total_ordering
class Version:
    first: int
    second: int
    third :int
    supported_functionalities: set

    def __init__(self, version_string):
        components = version_string.split('.')
        assert len(components) == 3
        self.first = int(components[0])
        self.second = int(components[1])
        self.third = int(components[2])

    def __lt__(self, other):
        return (self.first, self.second, self.third) < (other.first, other.second, other.third)

    def __eq__(self, other):
        return (self.first, self.second, self.third) == (other.first, other.second, other.third)


def earliest_version(versions: list[Version], functionality: Functionality) -> Version:
    supported_versions = filter(lambda v: functionality in v.supported_functionalities, versions)
    return min(supported_versions)
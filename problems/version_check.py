class Version:
    def __init__(self, version_string: str):
        self.version_string = version_string

    @classmethod
    def parse_version(cls, version_str):
        return (int(component) for component in version_str.split("."))

    @classmethod
    def get_earliest_version(
        cls,
        versions: list["Version"],
        functionality_map: dict["Version", bool],
    ) -> "Version":
        if not versions:
            return None
        return min(
            versions,
            key=(lambda v: (not functionality_map[v], tuple(cls.parse_version(v.version_string)))),
        )

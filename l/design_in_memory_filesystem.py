from dataclasses import dataclass


@dataclass(frozen=False)
class File:
    name: str
    content: list[str]

    def __eq__(self, o):
        try:
            return self.name == o.name and not any(
                c1 != c2 for c1, c2 in zip(self.content, o.content, strict=True)
            )
        except ValueError:
            return False

    def __hash__(self):
        return hash(f"{self.name},{''.join(self.content)}")

    def __repr__(self):
        return f"{self.name}, {self.content}"


@dataclass(frozen=False)
class Directory:
    name: str
    files: list[File]
    subdirectories: list["Directory"]

    def __repr__(self):
        return f"Name: {self.name} Directories: {list(self.subdirectories)}"

    def __eq__(self, other):
        return self.name == other.name and not any(
            f1 != f2 for f1, f2 in zip(self.files, other.files, strict=True)
        )


class FileSystem:
    def __init__(self):
        self.root: Directory = Directory("/", [], [])

    def _print(self, d: Directory):
        if not d:
            return
        print(d)

    def _find_directory_from_root(self, path, create_if_non_existent: bool = False) -> Directory:
        self._print(self.root)
        sub_paths = [p for p in path.split("/") if p]
        current_dir = self.root
        for sp in sub_paths:
            found_subdirectory = False
            for sb in current_dir.subdirectories:
                if sp == sb.name:
                    current_dir = sb
                    found_subdirectory = True
                    break
            if not found_subdirectory and create_if_non_existent:
                new_directory = Directory(sp, [], [])
                current_dir.subdirectories.append(new_directory)
                current_dir = new_directory
        return current_dir

    def ls(self, path: str) -> list[str]:
        d: Directory = self._find_directory_from_root(path)
        sub_paths = [p for p in path.split("/") if p]
        if sub_paths and sub_paths[-1] in [f.name for f in d.files]:
            return [sub_paths[-1]]
        lyst = [sb.name for sb in d.subdirectories]
        lyst.extend([f.name for f in d.files])
        return sorted(lyst)

    def mkdir(self, path: str) -> None:
        _: Directory = self._find_directory_from_root(path, create_if_non_existent=True)

    def addContentToFile(self, filePath: str, content: str) -> None:
        sub_paths = [p for p in filePath.split("/") if p]

        d: Directory = self._find_directory_from_root("/".join(sub_paths[:-1]))
        potential_files = [f for f in d.files if f.name == sub_paths[-1]]
        f: File | None = potential_files[0] if potential_files else None
        if not f:
            f = File(sub_paths[-1], [])
            d.files.append(f)
        f.content.append(content)

    def readContentFromFile(self, filePath: str) -> str:
        sub_paths = [p for p in filePath.split("/") if p]
        d: Directory = self._find_directory_from_root("/".join(sub_paths[:-1]))
        f: File = next(f for f in d.files if f.name == sub_paths[-1])
        return "".join(f.content)


# Your FileSystem object will be instantiated and called as such:
# obj = FileSystem()
# param_1 = obj.ls(path)
# obj.mkdir(path)
# obj.addContentToFile(filePath,content)
# param_4 = obj.readContentFromFile(filePath)

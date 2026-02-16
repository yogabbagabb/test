


def perform_mapping(symlink_map: dict[str, str], target):
    while target in symlink_map:
        target = symlink_map[target]
    return target


def cd(pwd: str, target: str, symlink_map: dict[str, str] = None) -> str:
    if symlink_map is None:
        symlink_map = {}
    if target == "" or not pwd:
        return pwd
    folders = pwd.split("/")
    paths = target.split("/")
    for p in paths:
        if p == "..":
            folders.pop()
            folders = perform_mapping(symlink_map, "/".join(folders)).split("/")
        elif p == "." or not p:
            continue
        else:
            folders.append(p)
            folders = perform_mapping(symlink_map, "/".join(folders)).split("/")
    return "/".join(folders) or "/"



'''
Paths mapping to paths that are in the map
Infinite Mapping A->B B->C C->A
Sanitizing the map for A -> A
'''
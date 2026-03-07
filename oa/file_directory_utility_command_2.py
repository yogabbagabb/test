def cd(pwd: str, input: str, sym_link_map={}) -> str:
    assert pwd, "pwd is None"
    assert input, "input is None"

    initial_paths = pwd.split("/") if pwd != "/" else [""]
    additional_paths = input.split("/")
    for p in additional_paths:
        if p == "" or p == ".":
            continue
        elif p == "..":
            initial_paths.pop(-1)
        else:
            initial_paths.append(p)

        new_directory = "/".join(initial_paths)
        if new_directory in sym_link_map:
            initial_paths = sym_link_map[new_directory].split("/")

    return "/".join(initial_paths) or "/"

from oa.file_directory_utility_command_2 import cd


# --- Part 1: Basic cd (no symlinks) ---

class TestBasicCd:

    def test_dot_stays_in_place(self):
        assert cd("/home/bugs", ".") == "/home/bugs"

    def test_relative_descend(self):
        assert cd("/home/bugs", "bunny") == "/home/bugs/bunny"

    def test_parent_then_sibling(self):
        assert cd("/home/bugs", "../daffy") == "/home/daffy"

    def test_go_up_one_level(self):
        assert cd("/home/bugs", "..") == "/home"

    def test_descend_nested_relative(self):
        assert cd("/home/bugs", "a/b/c") == "/home/bugs/a/b/c"

    def test_two_levels_up(self):
        assert cd("/a/b/c", "../..") == "/a"

    def test_two_levels_up_then_descend(self):
        assert cd("/a/b/c", "../../d") == "/a/d"

    def test_dot_at_start(self):
        assert cd("/home/bugs", "./bunny") == "/home/bugs/bunny"

    def test_multiple_dots(self):
        assert cd("/home/bugs", "./././.") == "/home/bugs"

    def test_no_symlink_map_provided(self):
        assert cd("/home/bugs", "bunny") == "/home/bugs/bunny"

    def test_empty_symlink_map_no_effect(self):
        assert cd("/home/bugs", "bunny", {}) == "/home/bugs/bunny"


# --- Part 2: Symlink resolution ---

class TestSymlinkBasic:

    def test_spec_example(self):
        assert cd(
            "/home/bugs",
            "lola/../basketball",
            {"/home/bugs/lola": "/home/lola"}
        ) == "/home/basketball"

    def test_enter_symlink_no_further_navigation(self):
        assert cd(
            "/home/bugs",
            "lola",
            {"/home/bugs/lola": "/home/lola"}
        ) == "/home/lola"

    def test_enter_symlink_then_descend(self):
        assert cd(
            "/home/bugs",
            "lola/basketball",
            {"/home/bugs/lola": "/home/lola"}
        ) == "/home/lola/basketball"

    def test_symlink_not_on_traversed_path_is_ignored(self):
        assert cd(
            "/home/bugs",
            "other",
            {"/home/bugs/lola": "/home/lola"}
        ) == "/home/bugs/other"

    def test_symlink_resolved_then_deeper_path(self):
        assert cd(
            "/home/bugs",
            "lola/data/file",
            {"/home/bugs/lola": "/home/lola"}
        ) == "/home/lola/data/file"


# --- Part 2: Symlink + parent (..) interactions ---

class TestSymlinkWithParent:

    def test_parent_after_symlink(self):
        # lola → /home/lola, then .. → /home, then basketball → /home/basketball
        result = cd(
            "/home/bugs",
            "lola/../basketball",
            {"/home/bugs/lola": "/home/lola"}
        )
        assert result == "/home/basketball"

    def test_double_parent_after_symlink(self):
        # lola → /home/lola, then ../.. from /home/lola → / , then bunny → /bunny
        assert cd(
            "/home/bugs",
            "lola/../../bunny",
            {"/home/bugs/lola": "/home/lola"}
        ) == "/bunny"

    def test_parent_triggers_symlink_on_parent_path(self):
        # ".." from /home/bugs/sub lands on /home/bugs which is a symlink
        assert cd(
            "/home/bugs/sub",
            "..",
            {"/home/bugs": "/other"}
        ) == "/other"

    def test_parent_then_into_symlink_dir(self):
        assert cd(
            "/home/bugs",
            "../lola",
            {"/home/lola": "/target"}
        ) == "/target"

    def test_dot_does_not_trigger_symlink_check(self):
        # "." skips the symlink check entirely — pwd symlink not re-evaluated
        result = cd(
            "/home/bugs/lola",
            ".",
            {"/home/bugs/lola": "/home/lola"}
        )
        assert result == "/home/bugs/lola"

    def test_symlink_then_go_up_and_enter_different(self):
        # After symlink resolves, ".." goes up inside symlink target, "other" is sibling
        assert cd(
            "/home/bugs",
            "lola/../other",
            {"/home/bugs/lola": "/home/lola"}
        ) == "/home/other"


# --- Part 2: Chained / multiple symlinks ---

class TestChainedSymlinks:

    def test_two_symlinks_in_sequence(self):
        # b → /x, then c → /final
        assert cd(
            "/a",
            "b/c",
            {"/a/b": "/x", "/x/c": "/final"}
        ) == "/final"

    def test_two_symlinks_with_further_navigation(self):
        assert cd(
            "/a",
            "b/c/d",
            {"/a/b": "/x", "/x/c": "/y"}
        ) == "/y/d"

    def test_first_symlink_no_second(self):
        assert cd(
            "/a",
            "b/sub",
            {"/a/b": "/x"}
        ) == "/x/sub"


# --- Part 2: Edge cases ---

class TestSymlinkEdgeCases:

    def test_symlink_at_root_level(self):
        assert cd(
            "/",
            "tmp",
            {"/tmp": "/private/tmp"}
        ) == "/private/tmp"

    def test_symlink_deep_path(self):
        assert cd(
            "/a/b/c",
            "d/e",
            {"/a/b/c/d": "/z"}
        ) == "/z/e"

    def test_symlink_on_final_step(self):
        assert cd(
            "/home",
            "bugs",
            {"/home/bugs": "/opt/bugs"}
        ) == "/opt/bugs"

    def test_no_partial_path_match(self):
        # "lolabig" is NOT the same entry as "lola"
        assert cd(
            "/home/bugs",
            "lolabig",
            {"/home/bugs/lola": "/home/lola"}
        ) == "/home/bugs/lolabig"

    def test_symlink_target_used_for_subsequent_symlink_lookup(self):
        # After /a/b resolves to /x, the next check is against /x/c, not /a/b/c
        assert cd(
            "/a",
            "b/c",
            {"/a/b": "/x", "/a/b/c": "/should_not_match", "/x/c": "/correct"}
        ) == "/correct"

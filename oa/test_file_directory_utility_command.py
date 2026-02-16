"""
Tests for cd(pwd, input) — given current directory and input path, output the directory to switch to.
"""

import pytest

from problems.file_directory_utility_command import cd


class TestCdPromptExamples:
    """Examples from the prompt."""

    def test_dot_stays_in_pwd(self) -> None:
        assert cd("/home/bugs", ".") == "/home/bugs"

    def test_relative_path_appends(self) -> None:
        assert cd("/home/bugs", "bunny") == "/home/bugs/bunny"

    def test_parent_then_name(self) -> None:
        assert cd("/home/bugs", "../daffy") == "/home/daffy"


class TestCdEdgeCases:
    """Additional edge cases for cd behavior."""

    def test_empty_input_stays_in_pwd(self) -> None:
        assert cd("/home/bugs", "") == "/home/bugs"

    def test_multiple_parents(self) -> None:
        assert cd("/home/a/b/c", "../../x") == "/home/a/x"

    def test_absolute_like_multiple_slashes(self) -> None:
        # input "a//b" or "a/b" — single segments
        assert cd("/home", "a/b") == "/home/a/b"

    def test_root_with_parent_undefined_behavior(self) -> None:
        # cd("/", "..") — often defined as stay at "/" or leave as-is
        result = cd("/", "..")
        assert result in ("/", "", "/..")  # implementation-dependent

    def test_trailing_slash_in_pwd(self) -> None:
        # "/home/bugs/" split gives ["", "home", "bugs", ""]; empty at end
        result = cd("/home/bugs/", "bunny")
        assert result.endswith("bunny")
        assert "bunny" in result


class TestCdPart2SymlinkMap:
    """Part 2: cd with symlink map — after each directory change, replace path if it exists in the map."""

    def test_prompt_example_lola_basketball(self) -> None:
        """cd("/home/bugs", "lola/../basketball", {"/home/bugs/lola": "/home/lola"}) -> path after symlink + .. + basketball."""
        result = cd(
            "/home/bugs",
            "lola/../basketball",
            {"/home/bugs/lola": "/home/lola"},
        )
        # After "lola" path becomes /home/lola; after ".." -> /home; after "basketball" -> /home/basketball
        assert result == "/home/basketball"

    def test_symlink_applied_after_single_segment(self) -> None:
        """Going into a directory that is a symlink replaces path with mapped value."""
        result = cd("/home/bugs", "lola", {"/home/bugs/lola": "/home/lola"})
        assert result == "/home/lola"

    def test_symlink_then_append(self) -> None:
        """After following symlink, further segments are under the resolved path."""
        result = cd(
            "/home/bugs",
            "lola/foo",
            {"/home/bugs/lola": "/home/lola"},
        )
        assert result == "/home/lola/foo"

    def test_chained_symlinks(self) -> None:
        """Path A maps to B, B maps to C; resolve until no more mapping."""
        result = cd(
            "/x",
            "a",
            {"/x/a": "/x/b", "/x/b": "/x/c"},
        )
        assert result == "/x/c"

    def test_no_symlink_match_unchanged(self) -> None:
        """Path not in map is left unchanged."""
        result = cd("/home/bugs", "other", {"/home/bugs/lola": "/home/lola"})
        assert result == "/home/bugs/other"

    def test_empty_symlink_map_same_as_part1(self) -> None:
        """Passing empty map (or None) behaves like Part 1."""
        assert cd("/home/bugs", "bunny", {}) == "/home/bugs/bunny"
        assert cd("/home/bugs", "../daffy", None) == "/home/daffy"

    def test_dot_ignored_with_symlink_map(self) -> None:
        """"." does not change path; no directory change so symlink not applied."""
        result = cd("/home/bugs", ".", {"/home/bugs": "/home/other"})
        assert result == "/home/bugs"

    def test_parent_from_root_with_symlink_map(self) -> None:
        """cd("/", "..", map) should stay at root."""
        result = cd("/", "..", {"/home": "/other"})
        assert result == "/"

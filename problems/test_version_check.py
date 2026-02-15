"""
Tests for Version.get_earliest_version and related logic.

Part 1: Given a list of versions, find the earliest version that supports the functionality.
Part 2: Corner cases — a lower version may support the functionality while a higher version does not.
"""

import pytest

from problems.version_check import Version


def _versions_with_support(
    version_support_pairs: list[tuple[str, bool]],
) -> tuple[list[Version], dict[Version, bool]]:
    """Build list of Version instances and a map from Version -> supports (for comparator).
    version_support_pairs: [(version_string, supports_functionality), ...]
    """
    versions: list[Version] = []
    support_map: dict[Version, bool] = {}
    for version_string, supports in version_support_pairs:
        v = Version(version_string)
        versions.append(v)
        support_map[v] = supports
    return versions, support_map


class TestPart1EarliestVersionThatSupports:
    """Part 1: Find the earliest version from the list that supports the functionality."""

    def test_empty_list_returns_none(self) -> None:
        versions, support_map = _versions_with_support([])
        result = Version.get_earliest_version(versions, support_map)
        assert result is None

    def test_single_version_supports(self) -> None:
        versions, support_map = _versions_with_support([("1.0.0", True)])
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "1.0.0"

    def test_single_version_does_not_support(self) -> None:
        versions, support_map = _versions_with_support([("1.0.0", False)])
        result = Version.get_earliest_version(versions, support_map)
        # Spec: "earliest version that supports" — if none support, expected behavior can be None or lowest version
        assert result is not None
        assert result.version_string == "1.0.0"

    def test_earliest_by_version_number_when_all_support(self) -> None:
        versions, support_map = _versions_with_support(
            [
                ("2.0.0", True),
                ("1.0.0", True),
                ("1.5.0", True),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "1.0.0"

    def test_earliest_among_supporters_only(self) -> None:
        versions, support_map = _versions_with_support(
            [
                ("3.0.0", False),
                ("1.0.0", True),
                ("2.0.0", True),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "1.0.0"
        assert support_map[result] is True

    def test_version_components_compared_numerically(self) -> None:
        versions, support_map = _versions_with_support(
            [
                ("1.10.0", True),
                ("1.2.0", True),
                ("1.9.0", True),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "1.2.0"

    def test_only_one_supports(self) -> None:
        versions, support_map = _versions_with_support(
            [
                ("1.0.0", False),
                ("2.0.0", True),
                ("3.0.0", False),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "2.0.0"
        assert support_map[result] is True


class TestPart2CornerCases:
    """Part 2: Lower version might support the functionality while a higher version does not."""

    def test_lower_supports_higher_does_not(self) -> None:
        """A lower version supports the functionality; a higher version does not. Earliest that supports is the lower one."""
        versions, support_map = _versions_with_support(
            [
                ("2.0.0", False),
                ("1.0.0", True),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "1.0.0"
        assert support_map[result] is True

    def test_middle_version_supports_others_do_not(self) -> None:
        """Only a middle version supports; lower and higher do not."""
        versions, support_map = _versions_with_support(
            [
                ("1.0.0", False),
                ("2.0.0", True),
                ("3.0.0", False),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "2.0.0"
        assert support_map[result] is True

    def test_no_version_supports_returns_lowest_version_or_none(self) -> None:
        """If no version supports the functionality, behavior: return None or lowest version by number."""
        versions, support_map = _versions_with_support(
            [
                ("3.0.0", False),
                ("1.0.0", False),
                ("2.0.0", False),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        # Current implementation returns smallest by comparator (lowest version when none support)
        assert result is not None
        assert result.version_string == "1.0.0"
        assert support_map[result] is False

    def test_multiple_supporters_earliest_by_version_wins(self) -> None:
        """Several support; earliest by version number (not list order) wins."""
        versions, support_map = _versions_with_support(
            [
                ("5.0.0", True),
                ("2.0.0", True),
                ("3.1.0", True),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "2.0.0"

    def test_comparator_orders_supporters_before_non_supporters(self) -> None:
        """Comparator must put versions that support the functionality before those that do not."""
        versions, support_map = _versions_with_support(
            [
                ("9.0.0", True),
                ("1.0.0", False),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "9.0.0"
        assert support_map[result] is True

    def test_single_component_versions(self) -> None:
        """Versions with one component (e.g. 1, 2, 3)."""
        versions, support_map = _versions_with_support(
            [
                ("3", True),
                ("1", True),
                ("2", True),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "1"

    def test_same_length_components_compared_correctly(self) -> None:
        """Versions 1.0.0 and 1.0.1 compared by third component."""
        versions, support_map = _versions_with_support(
            [
                ("1.0.1", True),
                ("1.0.0", True),
            ]
        )
        result = Version.get_earliest_version(versions, support_map)
        assert result is not None
        assert result.version_string == "1.0.0"


class TestParseVersion:
    """parse_version yields integer components."""

    def test_parse_version_returns_ints(self) -> None:
        components = list(Version.parse_version("1.2.3"))
        assert components == [1, 2, 3]

    def test_parse_version_single_component(self) -> None:
        components = list(Version.parse_version("42"))
        assert components == [42]

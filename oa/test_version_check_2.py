import pytest
from oa.version_check_2 import Functionality, Version, earliest_version


# Helper: build a Version with a pre-set supported_functionalities set
def make_version(version_string, functionalities=None):
    v = Version(version_string)
    v.supported_functionalities = set(functionalities or [])
    return v


# --- Version construction & comparison ---

class TestVersionParsing:

    def test_parses_three_components(self):
        v = make_version("1.2.3")
        assert v.first == 1
        assert v.second == 2
        assert v.third == 3

    def test_parses_large_numbers(self):
        v = make_version("100.200.300")
        assert v.first == 100
        assert v.second == 200
        assert v.third == 300

    def test_parses_zeros(self):
        v = make_version("0.0.0")
        assert v.first == 0
        assert v.second == 0
        assert v.third == 0

    def test_invalid_format_too_few_parts(self):
        with pytest.raises((AssertionError, Exception)):
            Version("1.2")

    def test_invalid_format_too_many_parts(self):
        with pytest.raises((AssertionError, Exception)):
            Version("1.2.3.4")


class TestVersionComparison:

    def test_less_than_by_first(self):
        assert Version("1.0.0") < Version("2.0.0")

    def test_less_than_by_second(self):
        assert Version("1.0.0") < Version("1.1.0")

    def test_less_than_by_third(self):
        assert Version("1.0.0") < Version("1.0.1")

    def test_equal_versions(self):
        assert Version("1.2.3") == Version("1.2.3")

    def test_greater_than(self):
        assert Version("2.0.0") > Version("1.9.9")

    def test_numeric_not_lexicographic_third(self):
        # 1.2.9 < 1.2.10 (numeric), would fail if lexicographic
        assert Version("1.2.9") < Version("1.2.10")

    def test_numeric_not_lexicographic_second(self):
        assert Version("1.9.0") < Version("1.10.0")

    def test_numeric_not_lexicographic_first(self):
        assert Version("9.0.0") < Version("10.0.0")

    def test_not_equal_different_third(self):
        assert Version("1.2.3") != Version("1.2.4")


# --- Functionality equality ---

class TestFunctionality:

    def test_same_name_equal(self):
        assert Functionality("auth") == Functionality("auth")

    def test_different_name_not_equal(self):
        assert Functionality("auth") != Functionality("logging")

    def test_same_name_same_object_in_set(self):
        f = Functionality("auth")
        s = {f}
        assert Functionality("auth") in s

    def test_case_sensitive(self):
        assert Functionality("Auth") != Functionality("auth")


# --- Part 1: Basic earliest_version ---

class TestEarliestVersionBasic:

    def test_single_version_supports_functionality(self):
        f = Functionality("auth")
        v = make_version("1.0.0", [f])
        result = earliest_version([v], f)
        assert result == Version("1.0.0")

    def test_two_versions_earlier_supports(self):
        f = Functionality("auth")
        v1 = make_version("1.0.0", [f])
        v2 = make_version("2.0.0", [f])
        assert earliest_version([v1, v2], f) == Version("1.0.0")

    def test_two_versions_later_supports(self):
        f = Functionality("auth")
        v1 = make_version("1.0.0", [])
        v2 = make_version("2.0.0", [f])
        assert earliest_version([v1, v2], f) == Version("2.0.0")

    def test_list_unordered_still_finds_min(self):
        f = Functionality("auth")
        v1 = make_version("3.0.0", [f])
        v2 = make_version("1.0.0", [f])
        v3 = make_version("2.0.0", [f])
        assert earliest_version([v1, v2, v3], f) == Version("1.0.0")

    def test_returns_version_object_not_string(self):
        f = Functionality("auth")
        v = make_version("1.0.0", [f])
        result = earliest_version([v], f)
        assert isinstance(result, Version)

    def test_multiple_functionalities_per_version(self):
        auth = Functionality("auth")
        logging = Functionality("logging")
        v1 = make_version("1.0.0", [logging])
        v2 = make_version("2.0.0", [auth, logging])
        # Only v2 supports auth
        assert earliest_version([v1, v2], auth) == Version("2.0.0")

    def test_correct_version_among_many(self):
        f = Functionality("search")
        versions = [
            make_version("1.0.0", []),
            make_version("1.1.0", []),
            make_version("1.2.0", [f]),
            make_version("1.3.0", [f]),
        ]
        assert earliest_version(versions, f) == Version("1.2.0")


# --- Part 2: Corner cases ---

class TestEarliestVersionCornerCases:

    def test_non_monotonic_lower_supports_higher_does_not(self):
        # A lower version supports the feature, a higher one does not
        f = Functionality("beta_feature")
        v1 = make_version("1.0.0", [f])    # supports
        v2 = make_version("2.0.0", [])     # does not
        v3 = make_version("3.0.0", [f])    # supports again
        assert earliest_version([v1, v2, v3], f) == Version("1.0.0")

    def test_only_middle_version_supports(self):
        f = Functionality("experimental")
        v1 = make_version("1.0.0", [])
        v2 = make_version("1.5.0", [f])
        v3 = make_version("2.0.0", [])
        assert earliest_version([v1, v2, v3], f) == Version("1.5.0")

    def test_only_highest_version_supports(self):
        f = Functionality("new")
        versions = [make_version(f"{i}.0.0", []) for i in range(1, 5)]
        versions.append(make_version("5.0.0", [f]))
        assert earliest_version(versions, f) == Version("5.0.0")

    def test_only_lowest_version_supports(self):
        f = Functionality("legacy")
        versions = [make_version("1.0.0", [f])]
        versions += [make_version(f"{i}.0.0", []) for i in range(2, 6)]
        assert earliest_version(versions, f) == Version("1.0.0")

    def test_no_version_supports_raises(self):
        f = Functionality("nonexistent")
        versions = [make_version("1.0.0", []), make_version("2.0.0", [])]
        with pytest.raises((ValueError, Exception)):
            earliest_version(versions, f)

    def test_empty_version_list_raises(self):
        f = Functionality("auth")
        with pytest.raises((ValueError, Exception)):
            earliest_version([], f)

    def test_single_version_no_support_raises(self):
        f = Functionality("auth")
        v = make_version("1.0.0", [])
        with pytest.raises((ValueError, Exception)):
            earliest_version([v], f)

    def test_different_functionality_object_same_name(self):
        # Two Functionality objects with the same name should be equal (dataclass equality)
        f1 = Functionality("auth")
        f2 = Functionality("auth")
        v = make_version("1.0.0", [f1])
        # f2 should match f1 since they have the same name
        result = earliest_version([v], f2)
        assert result == Version("1.0.0")

    def test_non_monotonic_patch_version(self):
        # Patch-level non-monotonic support
        f = Functionality("hotfix")
        v1 = make_version("1.0.1", [f])
        v2 = make_version("1.0.2", [])
        v3 = make_version("1.0.3", [f])
        assert earliest_version([v1, v2, v3], f) == Version("1.0.1")

    def test_non_monotonic_minor_version(self):
        f = Functionality("optional")
        v1 = make_version("1.2.0", [f])
        v2 = make_version("1.3.0", [])
        v3 = make_version("1.4.0", [f])
        assert earliest_version([v1, v2, v3], f) == Version("1.2.0")

    def test_version_with_no_functionalities_not_selected(self):
        f = Functionality("auth")
        v_empty = make_version("0.1.0", [])   # earlier but no support
        v_with  = make_version("1.0.0", [f])
        assert earliest_version([v_empty, v_with], f) == Version("1.0.0")

    def test_large_version_numbers(self):
        f = Functionality("auth")
        v1 = make_version("100.200.300", [f])
        v2 = make_version("100.200.301", [f])
        assert earliest_version([v1, v2], f) == Version("100.200.300")

    def test_numeric_comparison_not_lexicographic(self):
        # 1.2.9 < 1.2.10 numerically — ensure min() uses numeric order
        f = Functionality("auth")
        v9  = make_version("1.2.9",  [f])
        v10 = make_version("1.2.10", [f])
        assert earliest_version([v10, v9], f) == Version("1.2.9")

    def test_functionality_not_confused_with_different_name(self):
        auth    = Functionality("auth")
        logging = Functionality("logging")
        v = make_version("1.0.0", [logging])
        with pytest.raises((ValueError, Exception)):
            earliest_version([v], auth)

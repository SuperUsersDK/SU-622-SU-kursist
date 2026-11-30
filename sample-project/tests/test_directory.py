from lokalebooking.directory import UNKNOWN_DEPARTMENT


def test_find_by_initials_and_full_name(directory):
    assert directory.find("mh").name == "Mette Holm"
    assert directory.find("Anna Berg").initials == "AB"


def test_unique_first_name_is_enough(directory):
    assert directory.department_of("Mette") == "HR"


def test_ambiguous_first_name_is_unknown(directory):
    assert directory.find("Anna") is None
    assert directory.department_of("Anna") == UNKNOWN_DEPARTMENT


def test_departments_are_sorted_and_unique(directory):
    assert directory.departments() == ["Development", "HR", "Sales"]

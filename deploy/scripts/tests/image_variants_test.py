from pyshare.image_variants import _normalize_mode


def test_normalize_mode_is_case_insensitive() -> None:
    assert _normalize_mode("missingonly") == "MissingOnly"
    assert _normalize_mode("REPLACEALL") == "ReplaceAll"
    assert _normalize_mode("nonsense") == "nonsense"

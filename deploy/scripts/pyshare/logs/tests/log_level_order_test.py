from ..log_level import LOG_LEVEL_COLORS, LOG_LEVEL_ORDER


def test_that_all_log_levels_have_colors() -> None:
    order_set = set(LOG_LEVEL_ORDER)
    colors_set = set(LOG_LEVEL_COLORS.keys())
    missing = order_set ^ colors_set
    assert missing == set(), (
        f"Some log levels are missing colors, or some colors are missing order: {missing}"
    )

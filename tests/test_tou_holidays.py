"""Tests for the OEB's Time-of-Use and Ultra-Low Overnight holiday schedule."""

from datetime import date, timedelta

import pytest

from custom_components.ontario_energy_board.tou_holidays import (
    OntarioTouHolidays,
    easter_sunday,
    holiday_pricing_days,
    oeb_holidays,
)

# The OEB's published schedules, as "day of holiday pricing", so a moved holiday
# appears on the day it moved to. 2026 and 2027 are from
# https://www.oeb.ca/consumer-information-and-protection/electricity-rates/holiday-schedule-time-use-and-ultra-low
# and 2021 to 2025 from the Wayback Machine's copies of the OEB's pages (2021-12-03,
# 2023-06-05 and 2025-01-09). They cover every way a holiday can move: New Year's
# Day on a Saturday (2022) and a Sunday (2023), Canada Day on a Saturday (2023),
# Christmas on a Saturday (2021, 2027) and a Sunday (2022), and Boxing Day on a
# Saturday (2026).
OEB_PUBLISHED = {
    2021: {
        date(2021, 1, 1): "New Year's Day",
        date(2021, 2, 15): "Family Day",
        date(2021, 4, 2): "Good Friday",
        date(2021, 5, 24): "Victoria Day",
        date(2021, 7, 1): "Canada Day",
        date(2021, 8, 2): "Civic Holiday",
        date(2021, 9, 6): "Labour Day",
        date(2021, 10, 11): "Thanksgiving Day",
        date(2021, 12, 27): "Christmas Day",
        date(2021, 12, 28): "Boxing Day",
    },
    2022: {
        date(2022, 1, 3): "New Year's Day",
        date(2022, 2, 21): "Family Day",
        date(2022, 4, 15): "Good Friday",
        date(2022, 5, 23): "Victoria Day",
        date(2022, 7, 1): "Canada Day",
        date(2022, 8, 1): "Civic Holiday",
        date(2022, 9, 5): "Labour Day",
        date(2022, 10, 10): "Thanksgiving Day",
        date(2022, 12, 26): "Christmas Day",
        date(2022, 12, 27): "Boxing Day",
    },
    2023: {
        date(2023, 1, 2): "New Year's Day",
        date(2023, 2, 20): "Family Day",
        date(2023, 4, 7): "Good Friday",
        date(2023, 5, 22): "Victoria Day",
        date(2023, 7, 3): "Canada Day",
        date(2023, 8, 7): "Civic Holiday",
        date(2023, 9, 4): "Labour Day",
        date(2023, 10, 9): "Thanksgiving Day",
        date(2023, 12, 25): "Christmas Day",
        date(2023, 12, 26): "Boxing Day",
    },
    2024: {
        date(2024, 1, 1): "New Year's Day",
        date(2024, 2, 19): "Family Day",
        date(2024, 3, 29): "Good Friday",
        date(2024, 5, 20): "Victoria Day",
        date(2024, 7, 1): "Canada Day",
        date(2024, 8, 5): "Civic Holiday",
        date(2024, 9, 2): "Labour Day",
        date(2024, 10, 14): "Thanksgiving Day",
        date(2024, 12, 25): "Christmas Day",
        date(2024, 12, 26): "Boxing Day",
    },
    2025: {
        date(2025, 1, 1): "New Year's Day",
        date(2025, 2, 17): "Family Day",
        date(2025, 4, 18): "Good Friday",
        date(2025, 5, 19): "Victoria Day",
        date(2025, 7, 1): "Canada Day",
        date(2025, 8, 4): "Civic Holiday",
        date(2025, 9, 1): "Labour Day",
        date(2025, 10, 13): "Thanksgiving Day",
        date(2025, 12, 25): "Christmas Day",
        date(2025, 12, 26): "Boxing Day",
    },
    2026: {
        date(2026, 1, 1): "New Year's Day",
        date(2026, 2, 16): "Family Day",
        date(2026, 4, 3): "Good Friday",
        date(2026, 5, 18): "Victoria Day",
        date(2026, 7, 1): "Canada Day",
        date(2026, 8, 3): "Civic Holiday",
        date(2026, 9, 7): "Labour Day",
        date(2026, 10, 12): "Thanksgiving Day",
        date(2026, 12, 25): "Christmas Day",
        date(2026, 12, 28): "Boxing Day",
    },
    2027: {
        date(2027, 1, 1): "New Year's Day",
        date(2027, 2, 15): "Family Day",
        date(2027, 3, 26): "Good Friday",
        date(2027, 5, 24): "Victoria Day",
        date(2027, 7, 1): "Canada Day",
        date(2027, 8, 2): "Civic Holiday",
        date(2027, 9, 6): "Labour Day",
        date(2027, 10, 11): "Thanksgiving Day",
        date(2027, 12, 27): "Christmas Day",
        date(2027, 12, 28): "Boxing Day",
    },
}


@pytest.mark.parametrize("year", sorted(OEB_PUBLISHED))
def test_matches_the_oeb_published_schedule(year):
    assert holiday_pricing_days(year) == OEB_PUBLISHED[year]


@pytest.mark.parametrize(
    "day",
    [
        date(2026, 4, 6),  # Easter Monday
        date(2027, 3, 29),  # Easter Monday
        date(2026, 11, 11),  # Remembrance Day, a Wednesday
        date(2027, 11, 11),  # Remembrance Day, a Thursday
        date(2026, 9, 30),  # National Day for Truth and Reconciliation
        date(2026, 12, 24),  # Christmas Eve
        date(2026, 12, 31),  # New Year's Eve
    ],
)
def test_days_off_that_the_oeb_does_not_price_as_holidays(day):
    assert day not in OntarioTouHolidays()


@pytest.mark.parametrize(
    "holiday, priced_on",
    [
        # Canada Day on a Saturday (OEB 2023) and on a Sunday both move to
        # Monday.
        (date(2023, 7, 1), date(2023, 7, 3)),
        (date(2029, 7, 1), date(2029, 7, 2)),
        # Canada Day on a Saturday in 2028, which the holidays package's
        # Ontario calendar does not move at all.
        (date(2028, 7, 1), date(2028, 7, 3)),
    ],
)
def test_weekend_holidays_move_to_the_next_free_weekday(holiday, priced_on):
    days = holiday_pricing_days(holiday.year)
    assert holiday not in days
    assert days[priced_on] == oeb_holidays(holiday.year)[holiday]


@pytest.mark.parametrize("year", range(2000, 2101))
def test_every_year_prices_ten_distinct_weekdays(year):
    days = holiday_pricing_days(year)

    assert len(days) == 10
    assert sorted(days.values()) == sorted(oeb_holidays(year).values())
    assert all(day.weekday() < 5 and day.year == year for day in days)

    for day, name in days.items():
        observed = next(d for d, n in oeb_holidays(year).items() if n == name)
        # Never moved backwards, and only ever across a weekend or another
        # holiday.
        assert day >= observed
        between = (observed + timedelta(days=n) for n in range((day - observed).days))
        assert all(
            d.weekday() >= 5 or d in oeb_holidays(year) or d in days for d in between
        )


@pytest.mark.parametrize(
    "year, sunday",
    [
        (2008, date(2008, 3, 23)),
        (2011, date(2011, 4, 24)),
        (2024, date(2024, 3, 31)),
        (2025, date(2025, 4, 20)),
        (2026, date(2026, 4, 5)),
        (2027, date(2027, 3, 28)),
        (2038, date(2038, 4, 25)),  # the latest possible date
        (2285, date(2285, 3, 22)),  # the earliest possible date
    ],
)
def test_easter_sunday(year, sunday):
    assert easter_sunday(year) == sunday


def test_container_ignores_non_dates():
    assert "2026-12-25" not in OntarioTouHolidays()
    assert None not in OntarioTouHolidays()

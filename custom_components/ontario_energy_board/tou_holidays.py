"""The holidays the Ontario Energy Board prices as weekends.

This module is deliberately free of Home Assistant imports, and of the
``holidays`` package: the OEB's list is short, fixed and its own. It is not
Ontario's statutory holidays, nor any category of them. It includes the Civic
Holiday, which is not statutory, and leaves out Easter Monday and Remembrance
Day, which the ``holidays`` package lists as optional Ontario holidays.

The OEB publishes the schedule each year at
https://www.oeb.ca/consumer-information-and-protection/electricity-rates/holiday-schedule-time-use-and-ultra-low
The same ten holidays are priced as weekends for Time-of-Use and Ultra-Low
Overnight, and "if a holiday falls on a weekend, the next weekday (that is not
also a holiday) will have the holiday prices in effect all day".
"""

from datetime import date, timedelta
from functools import cache

SATURDAY = 5


def easter_sunday(year: int) -> date:
    """Western Easter, by the anonymous Gregorian algorithm (Meeus/Jones/Butcher)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7  # noqa: E741 - the algorithm's own name
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def nth_monday(year: int, month: int, n: int) -> date:
    """The nth Monday of a month."""
    first = date(year, month, 1)
    return first + timedelta(days=(7 - first.weekday()) % 7 + 7 * (n - 1))


def victoria_day(year: int) -> date:
    """The last Monday before May 25th."""
    may_24 = date(year, 5, 24)
    return may_24 - timedelta(days=may_24.weekday())


def oeb_holidays(year: int) -> dict[date, str]:
    """The OEB's ten holidays on their calendar dates, before any are moved."""
    return {
        date(year, 1, 1): "New Year's Day",
        nth_monday(year, 2, 3): "Family Day",
        easter_sunday(year) - timedelta(days=2): "Good Friday",
        victoria_day(year): "Victoria Day",
        date(year, 7, 1): "Canada Day",
        nth_monday(year, 8, 1): "Civic Holiday",
        nth_monday(year, 9, 1): "Labour Day",
        nth_monday(year, 10, 2): "Thanksgiving Day",
        date(year, 12, 25): "Christmas Day",
        date(year, 12, 26): "Boxing Day",
    }


@cache
def holiday_pricing_days(year: int) -> dict[date, str]:
    """The weekdays a year's holidays are priced on, and which holiday each is.

    In date order, each holiday takes the first weekday on or after it that no
    earlier holiday has taken. This is how the OEB's published schedules
    assign them, including when that pushes a weekday holiday along: in 2022,
    Christmas fell on a Sunday and was priced on Monday, December 26th, and
    Boxing Day on Tuesday the 27th.

    A weekend holiday needs no day of its own, since weekends are already
    priced the same way, so only the weekday it moves to is listed.
    """
    days: dict[date, str] = {}

    for day, name in sorted(oeb_holidays(year).items()):
        while day.weekday() >= SATURDAY or day in days:
            day += timedelta(days=1)
        days[day] = name

    return days


class OntarioTouHolidays:
    """A ``Container[date]`` of the weekdays priced as holidays, for any year."""

    def __contains__(self, day: object) -> bool:
        # A moved holiday never leaves its year: the latest, Boxing Day on a
        # Sunday after Christmas on a Saturday, lands on December 28th.
        return isinstance(day, date) and day in holiday_pricing_days(day.year)

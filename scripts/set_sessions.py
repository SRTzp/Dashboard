"""SET closures aligned with the Dashboard's defaultSetDays and public relay."""
import datetime as dt
import http.client
import json
import urllib.request

CALENDAR_URL = 'https://rb-delivery-7hf42.srtp.chatgpt.site/v1/set-calendar'
FALLBACK = {
    2026: '01-01 01-02 03-03 04-06 04-13 04-14 04-15 05-01 05-04 06-01 06-03 07-28 07-29 08-12 10-13 10-16 10-23 12-07 12-10 12-16 12-31',
    2027: '01-01 02-22 04-06 04-13 04-14 04-15 05-03 05-04 05-20 06-03 07-19 07-28 08-12 10-13 10-25 12-06 12-10 12-31',
}
_calendar = {y: (dt.date.min, set(days.split())) for y, days in FALLBACK.items()}


def install_calendar(rows, today):
    """Accept complete years independently. Never roll back known closures."""
    accepted = 0
    if not isinstance(rows, dict):
        return 0
    for year, row in rows.items():
        try:
            y = int(year)
            checked = dt.date.fromisoformat(row['checked'])
            prior, required = _calendar.get(y, (dt.date.min, set()))
            if checked.isoformat() != row['checked'] or not prior <= checked <= today:
                continue
            if not isinstance(row['days'], str) or len(row['days']) > 192:
                continue
            days = row['days'].split(' ')
            if not 15 <= len(days) <= 32 or sorted(set(days)) != days or not required.issubset(days):
                continue
            dates = [dt.date.fromisoformat(year + '-' + item) for item in days]
            if any(d.weekday() >= 5 for d in dates) or [d.isoformat()[5:] for d in dates] != days:
                continue
            _calendar[y] = checked, set(days)
            accepted += 1
        except (ValueError, TypeError, KeyError, OverflowError):
            continue
    return accepted


def refresh_calendar():
    try:
        with urllib.request.urlopen(CALENDAR_URL, timeout=6) as response:
            if response.geturl() != CALENDAR_URL:
                raise ValueError('unexpected redirect')
            rows = json.loads(response.read(65536))
        if install_calendar(rows, dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date()):
            return
    except (OSError, ValueError, RecursionError, http.client.HTTPException):
        pass
    print('SET calendar unavailable, using fallback')


def covered(year):
    return year in _calendar


def is_session(day):
    return day.weekday() < 5 and (not covered(day.year) or day.isoformat()[5:] not in _calendar[day.year][1])


def last_completed_session(now_utc):
    day = now_utc.date() if now_utc.hour >= 11 else now_utc.date() - dt.timedelta(days=1)
    while not is_session(day):
        day -= dt.timedelta(days=1)
    return day

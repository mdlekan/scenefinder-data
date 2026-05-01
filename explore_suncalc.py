from suncalc import get_times
from datetime import datetime, date
import pytz

# Test with Maroon Bells coordinates
lat = 39.0708
lng = -106.9390

# Representative dates
summer_date = date(2026, 6, 21)
fall_date   = date(2026, 9, 21)
spring_date = date(2026, 3, 21)
winter_date = date(2026, 12, 21)

mountain_tz = pytz.timezone('America/Denver')
utc_tz      = pytz.timezone('UTC')

def print_sun_times(label, d, lat, lng):
    dt = datetime(d.year, d.month, d.day, 18, 0, 0)
    times = get_times(dt, lng, lat)

    def to_mountain(ts):
        # Localize as UTC first, then convert to Mountain
        return ts.tz_localize('UTC').astimezone(mountain_tz)

    sunrise      = to_mountain(times['sunrise'])
    sunset       = to_mountain(times['sunset'])
    solar_noon   = to_mountain(times['solar_noon'])
    golden_start = to_mountain(times['golden_hour'])
    golden_end   = to_mountain(times['golden_hour_end'])

    print(f"\n{label}")
    print(f"  Sunrise:          {sunrise.strftime('%I:%M %p')}")
    print(f"  Morning golden:   {golden_end.strftime('%I:%M %p')} - {sunrise.strftime('%I:%M %p')}")
    print(f"  Solar noon:       {solar_noon.strftime('%I:%M %p')}")
    print(f"  Evening golden:   {golden_start.strftime('%I:%M %p')} - {sunset.strftime('%I:%M %p')}")
    print(f"  Sunset:           {sunset.strftime('%I:%M %p')}")

print("=== Maroon Bells Sun Times ===")
print_sun_times("Summer (Jun 21)", summer_date, lat, lng)
print_sun_times("Fall   (Sep 21)", fall_date,   lat, lng)
print_sun_times("Spring (Mar 21)", spring_date, lat, lng)
print_sun_times("Winter (Dec 21)", winter_date, lat, lng)
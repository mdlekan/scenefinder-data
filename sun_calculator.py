import pandas as pd
from pandas import Timestamp
from sqlalchemy import create_engine, text
from suncalc import get_times
from datetime import datetime, date
import pytz

engine = create_engine("postgresql+psycopg2://plein_air_user:plein_air_pass@localhost:5432/plein_air")

mountain_tz = pytz.timezone('America/Denver')

SEASON_DATES = {
    'Spring': date(2026,4,15),
    'Summer': date(2026,7,15),
    'Fall': date(2026,10,15),
    'Winter':     date(2026, 1, 15),
    'Year-round': date(2026, 7, 15)
}

def to_mountain(ts: Timestamp) -> Timestamp:
    """Calculate sun times for a location and season."""
    return ts.tz_localize('UTC').astimezone(mountain_tz);

def calculate_sun_times(lat: float, lng: float, season: str) -> dict[str, str]:
    """Calculate sun times for a location and season."""
    d: date = SEASON_DATES.get(season, SEASON_DATES['Summer'])
    dt: datetime = datetime(d.year, d.month, d.day, 18, 0, 0)
    times: dict = get_times(dt, lng, lat)

    return {
        'sunrise_time':        to_mountain(times['sunrise']).strftime('%I:%M %p'),
        'sunset_time':         to_mountain(times['sunset']).strftime('%I:%M %p'),
        'morning_golden_hour': to_mountain(times['golden_hour_end']).strftime('%I:%M %p'),
        'evening_golden_hour': to_mountain(times['golden_hour']).strftime('%I:%M %p'),
        'solar_noon_time':     to_mountain(times['solar_noon']).strftime('%I:%M %p'),
    }

def determine_best_time(sun_times: dict[str, str], current_best: str | None) -> str:
    """Determine best time of day based on sun calculations."""
    standard_values: list[str] = ['Morning', 'Golden hour', 'Midday', 'Sunset', 'Sunrise']

    if current_best and current_best not in standard_values:
        return current_best
    elif current_best == 'Sunrise':
        return 'Sunrise'
    elif current_best in ['Morning', 'Golden hour']:
        return 'Morning'
    elif current_best == 'Midday':
        return 'Midday'
    elif current_best in ['Sunset', 'Golden hour']:
        return 'Golden hour'
    else:
        return 'Morning'


# ── Main Pipeline ─────────────────────────────────────────────────

print("Loading locations from database...")

df = pd.read_sql("""
             SELECT id, name,  
                 ST_Y(geom) as lat,
                 ST_X(geom) as lng,
                 best_season,
                 best_time_of_day
             FROM locations
             ORDER BY id """, engine)


print(f"Loaded {len(df)} locations\n")

updated = 0
errors = 0

with engine.connect() as conn:
    for index, row in df.iterrows():
        try:
            # Calculate sun times
            sun_times = calculate_sun_times(
                row['lat'],
                row['lng'],
                row['best_season']
            )

            # Determine best time
            best_time = determine_best_time(
                sun_times,
                row['best_time_of_day']
            )

            # Update the database
            conn.execute(text("""
                UPDATE locations SET
                    sunrise_time         = :sunrise_time,
                    sunset_time          = :sunset_time,
                    morning_golden_hour  = :morning_golden_hour,
                    evening_golden_hour  = :evening_golden_hour,
                    solar_noon_time      = :solar_noon_time,
                    best_time_of_day     = :best_time_of_day
                WHERE id = :id
            """), {
                'sunrise_time':        sun_times['sunrise_time'],
                'sunset_time':         sun_times['sunset_time'],
                'morning_golden_hour': sun_times['morning_golden_hour'],
                'evening_golden_hour': sun_times['evening_golden_hour'],
                'solar_noon_time':     sun_times['solar_noon_time'],
                'best_time_of_day':    best_time,
                'id':                  int(row['id'])
            })

            print(f"✅ {row['name']}")
            print(f"     Season:          {row['best_season']}")
            print(f"     Sunrise:         {sun_times['sunrise_time']}")
            print(f"     Morning golden:  {sun_times['morning_golden_hour']}")
            print(f"     Solar noon:      {sun_times['solar_noon_time']}")
            print(f"     Evening golden:  {sun_times['evening_golden_hour']}")
            print(f"     Sunset:          {sun_times['sunset_time']}")
            print(f"     Best time:       {best_time}\n")

            updated += 1

        except Exception as e:
            print(f"❌ Error processing {row['name']}: {e}")
            errors += 1

    conn.commit()


print("─" * 40)
print(f"✅ Updated: {updated}")
print(f"❌ Errors:  {errors}")
print("─" * 40)

# Show summary
print("\nSummary by season:")
summary = pd.read_sql("""
    SELECT best_season,
           AVG(EXTRACT(HOUR FROM sunrise_time::time)) as avg_sunrise_hour,
           COUNT(*) as location_count
    FROM locations
    GROUP BY best_season
    ORDER BY best_season
""", engine)
print(summary)


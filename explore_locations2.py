import pandas as pd
from sqlalchemy import create_engine

# Database connection
engine = create_engine(
    "postgresql+psycopg2://plein_air_user:plein_air_pass@localhost:5432/plein_air"
)

# Read locations into a DataFrame
df = pd.read_sql("SELECT * FROM locations", engine)

print("── Original elevation (ft) ──────────────────")
print(df[['name', 'elevation_ft']].head(5))

# ── Example 1 — Lambda ────────────────────────────────────────────
# Convert elevation from feet to meters using a lambda
df['elevation_m'] = df['elevation_ft'].apply(lambda x: round(x * 0.3048, 1))

print("\n── Elevation converted to meters ────────────")
print(df[['name', 'elevation_ft', 'elevation_m']].head(5))

# ── Example 2 — Named Function ────────────────────────────────────
# Categorize elevation into zones using a named function
def categorize_elevation(elevation_ft):
    if elevation_ft < 7000:
        return 'Foothills'
    elif elevation_ft < 9000:
        return 'Montane'
    elif elevation_ft < 11000:
        return 'Subalpine'
    else:
        return 'Alpine'

df['elevation_zone'] = df['elevation_ft'].apply(categorize_elevation)

print("\n── Elevation zones ──────────────────────────")
print(df[['name', 'elevation_ft', 'elevation_zone']].head(10))

# ── Example 3 — Multiple Columns ─────────────────────────────────
# Flag locations that need a permit AND are hard difficulty
def is_challenging(row):
    return row['permit_required'] == True and row['difficulty'] == 'Hard'

df['is_challenging'] = df.apply(is_challenging, axis=1)

print("\n── Challenging locations ────────────────────")
print(df[df['is_challenging']][['name', 'difficulty', 'permit_required']])

# ── Example 4 — String Operation ─────────────────────────────────
# Normalize region names to uppercase
df['region_upper'] = df['region'].apply(lambda x: x.upper() if pd.notna(x) else x)

print("\n── Regions uppercased ───────────────────────")
print(df[['region', 'region_upper']].head(5))

# ── Summary Stats ─────────────────────────────────────────────────
print("\n── Elevation zone counts ────────────────────")
print(df['elevation_zone'].value_counts())

print("\n── Average elevation by zone ────────────────")
print(df.groupby('elevation_zone')['elevation_ft'].mean().round(0))
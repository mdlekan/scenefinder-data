import pandas as pd
from sqlalchemy import create_engine, text

# Database connection
engine = create_engine(
    "postgresql+psycopg2://plein_air_user:plein_air_pass@localhost:5432/plein_air"
)

# Allowed values for season
VALID_SEASONS = ['Spring', 'Summer', 'Fall', 'Winter', 'Year-round']

# ── Validation Functions ──────────────────────────────────────────

def validate_name(row):
    if pd.isna(row['name']) or str(row['name']).strip() == '':
        return "Name is required"
    return None

def validate_latitude(row):
    try:
        lat = float(row['latitude'])
        if lat < -90 or lat > 90:
            return f"Latitude {lat} is out of range (-90 to 90)"
    except (ValueError, TypeError):
        return f"Latitude '{row['latitude']}' is not a valid number"
    return None

def validate_longitude(row):
    try:
        lng = float(row['longitude'])
        if lng < -180 or lng > 180:
            return f"Longitude {lng} is out of range (-180 to 180)"
    except (ValueError, TypeError):
        return f"Longitude '{row['longitude']}' is not a valid number"
    return None

def validate_elevation(row):
    try:
        elev = float(row['elevation_ft'])
        if elev < 0:
            return f"Elevation {elev} cannot be negative"
    except (ValueError, TypeError):
        return f"Elevation '{row['elevation_ft']}' is not a valid number"
    return None

def validate_season(row):
    if row['best_season'] not in VALID_SEASONS:
        return f"Season '{row['best_season']}' is not valid. Must be one of {VALID_SEASONS}"
    return None

def validate_row(row):
    """Run all validations on a row and return list of errors."""
    errors = []
    for validator in [
        validate_name,
        validate_latitude,
        validate_longitude,
        validate_elevation,
        validate_season
    ]:
        error = validator(row)
        if error:
            errors.append(error)
    return errors

# ── Main Pipeline ─────────────────────────────────────────────────

# Read CSV
df = pd.read_csv('locations.csv')
print(f"Loaded {len(df)} rows from CSV")
print()

inserted = 0
skipped  = 0
errors   = 0

with engine.connect() as conn:
    for index, row in df.iterrows():

        # Validate the row first
        validation_errors = validate_row(row)
        if validation_errors:
            print(f"❌ Row {index + 1} '{row['name']}' failed validation:")
            for error in validation_errors:
                print(f"     - {error}")
            errors += 1
            continue

        # Check for duplicates
        existing = conn.execute(
            text("SELECT id FROM locations WHERE name = :name"),
            {"name": row['name']}
        ).fetchone()

        if existing:
            print(f"⚠️  Skipping '{row['name']}' — already exists")
            skipped += 1
            continue

        # Insert the row
        conn.execute(text("""
            INSERT INTO locations (
                name, description, geom,
                elevation_ft, best_season, best_time_of_day,
                access_notes, difficulty, parking_notes,
                permit_required, region, tags
            ) VALUES (
                :name, :description,
                ST_SetSRID(ST_MakePoint(:longitude, :latitude), 4326),
                :elevation_ft, :best_season, :best_time_of_day,
                :access_notes, :difficulty, :parking_notes,
                :permit_required, :region,
                string_to_array(:tags, ',')
            )
        """), {
            "name":             row['name'],
            "description":      row['description'],
            "latitude":         float(row['latitude']),
            "longitude":        float(row['longitude']),
            "elevation_ft":     int(row['elevation_ft']),
            "best_season":      row['best_season'],
            "best_time_of_day": row['best_time_of_day'],
            "access_notes":     row['access_notes'],
            "difficulty":       row['difficulty'],
            "parking_notes":    row['parking_notes'],
            "permit_required":  bool(row['permit_required']),
            "region":           row['region'],
            "tags":             row['tags']
        })

        inserted += 1
        print(f"✅ Inserted '{row['name']}'")

    conn.commit()

# Summary
print()
print("─" * 40)
print(f"✅ Inserted : {inserted}")
print(f"⚠️  Skipped  : {skipped}")
print(f"❌ Errors   : {errors}")
print("─" * 40)
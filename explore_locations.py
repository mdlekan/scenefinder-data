import pandas as pd
from sqlalchemy import create_engine

# Connection to your local Docker database
engine = create_engine(
    "postgresql+psycopg2://plein_air_user:plein_air_pass@localhost:5432/plein_air"
)

# Read the entire locations table into a DataFrame
df = pd.read_sql("SELECT * FROM locations", engine)

# Print basic info about the DataFrame
print("Shape:", df.shape)
print("\nColumn names:")
print(df.columns.tolist())
print("\nFirst 3 rows:")
print(df.head(3))

# How many locations per region?
print("\nLocations per region:")
print(df['region'].value_counts())

# How many locations per season?
print("\nLocations per season:")
print(df['best_season'].value_counts())

# What is the average elevation?
print("\nAverage elevation:")
print(df['elevation_ft'].mean())
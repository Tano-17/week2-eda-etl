"""
Week 2 Assignment — Part B: Mini ETL Pipeline
Source : PokeAPI (https://pokeapi.co/api/v2/pokemon)
Goal   : Extract -> Transform -> Load (save to CSV)
"""

import sys, os, time, warnings
sys.stdout.reconfigure(encoding='utf-8')
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

print("=" * 60)
print("PART B — MINI ETL PIPELINE")
print("Source: PokeAPI (Pokemon data)")
print("=" * 60)

# ===================================================================
# PHASE 1: EXTRACT — Fetch data from the API
# ===================================================================
print("\n[1/3] EXTRACT — Fetching Pokemon data from API...")

API_URL = "https://pokeapi.co/api/v2/pokemon?limit=100"

try:
    # Step 1: Get list of 100 Pokemon
    response = requests.get(API_URL, timeout=15)
    response.raise_for_status()
    pokemon_list = response.json()['results']
    print(f"   Status code : {response.status_code}")
    print(f"   Pokemon found: {len(pokemon_list)}")

    # Step 2: Fetch detailed data for each Pokemon
    print("   Fetching details for each Pokemon (this may take a moment)...")
    raw_data = []
    for i, poke in enumerate(pokemon_list):
        detail = requests.get(poke['url'], timeout=10).json()
        raw_data.append(detail)
        # Progress indicator every 25
        if (i + 1) % 25 == 0:
            print(f"   ... {i + 1}/{len(pokemon_list)} fetched")

    print(f"   All {len(raw_data)} Pokemon details fetched!")

except requests.exceptions.ConnectionError:
    print("   ERROR: No internet connection. Cannot reach the API.")
    print("   Exiting — please check your internet and try again.")
    sys.exit(1)
except requests.exceptions.Timeout:
    print("   ERROR: API request timed out.")
    print("   The server might be overloaded — try again later.")
    sys.exit(1)
except requests.exceptions.HTTPError as e:
    print(f"   ERROR: API returned an error — {e}")
    print("   The API may be temporarily down.")
    sys.exit(1)
except requests.exceptions.RequestException as e:
    print(f"   ERROR: Unexpected request error — {e}")
    sys.exit(1)

# ===================================================================
# PHASE 2: TRANSFORM — Parse, clean, and engineer features
# ===================================================================
print("\n[2/3] TRANSFORM — Cleaning and structuring data...")

# -- Parse nested JSON into flat records --
records = []
for poke in raw_data:
    types = [t['type']['name'] for t in poke.get('types', [])]
    stats = {s['stat']['name']: s['base_stat'] for s in poke.get('stats', [])}

    records.append({
        'id':              poke.get('id'),
        'name':            poke.get('name', '').capitalize(),
        'type_1':          types[0] if len(types) > 0 else None,
        'type_2':          types[1] if len(types) > 1 else None,
        'height_dm':       poke.get('height'),          # decimetres
        'weight_hg':       poke.get('weight'),           # hectograms
        'base_experience': poke.get('base_experience'),
        'hp':              stats.get('hp'),
        'attack':          stats.get('attack'),
        'defense':         stats.get('defense'),
        'sp_attack':       stats.get('special-attack'),
        'sp_defense':      stats.get('special-defense'),
        'speed':           stats.get('speed'),
    })

df = pd.DataFrame(records)
rows_before = len(df)

print(f"\n   Raw shape: {df.shape[0]} rows x {df.shape[1]} columns")
print(f"\n   Missing values BEFORE cleaning:")
missing = df.isnull().sum()
for col, cnt in missing.items():
    if cnt > 0:
        print(f"     {col}: {cnt}")
if missing.sum() == 0:
    print("     None!")

# -- Fill nulls --
df['type_2'].fillna('None', inplace=True)              # Many Pokemon are single-type
df['base_experience'].fillna(df['base_experience'].median(), inplace=True)

# -- Convert units to standard --
df['height_m']  = (df['height_dm'] / 10).round(2)      # decimetres -> metres
df['weight_kg'] = (df['weight_hg'] / 10).round(2)      # hectograms -> kilograms

# -- Feature engineering --
df['total_stats'] = df[['hp', 'attack', 'defense', 'sp_attack', 'sp_defense', 'speed']].sum(axis=1)
df['bmi'] = (df['weight_kg'] / (df['height_m'] ** 2)).round(2)
df['power_tier'] = pd.cut(
    df['total_stats'],
    bins=[0, 300, 400, 500, float('inf')],
    labels=['Weak', 'Average', 'Strong', 'Elite']
)

rows_after = len(df)

print(f"\n   Missing values AFTER cleaning:")
missing_after = df.isnull().sum()
has_missing = False
for col, cnt in missing_after.items():
    if cnt > 0:
        print(f"     {col}: {cnt}")
        has_missing = True
if not has_missing:
    print("     None!")

# -- Before vs After comparison (stretch goal) --
print(f"\n   --- Before vs After ---")
print(f"   Rows before : {rows_before}")
print(f"   Rows after  : {rows_after}")
print(f"   Rows removed: {rows_before - rows_after}")
print(f"   Columns     : {df.shape[1]} (13 extracted + 4 engineered)")

# ===================================================================
# PHASE 3: LOAD — Save clean DataFrame to CSV
# ===================================================================
print("\n[3/3] LOAD — Saving clean data to CSV...")

output_path = os.path.join(BASE_DIR, 'pokemon_etl.csv')
df.to_csv(output_path, index=False)

print(f"   Saved: pokemon_etl.csv")
print(f"   Final shape: {df.shape[0]} rows x {df.shape[1]} columns")

# ===================================================================
# SUMMARY
# ===================================================================
print("\n" + "=" * 60)
print("ETL PIPELINE SUMMARY")
print("=" * 60)

print(f"""
  EXTRACT:
    - Source    : {API_URL}
    - Status    : {response.status_code} OK
    - Raw count : {len(raw_data)} Pokemon

  TRANSFORM:
    - Parsed nested JSON (types, stats) into flat columns
    - Filled missing type_2 ('None' for single-type Pokemon)
    - Filled missing base_experience with median
    - Converted height (dm -> m) and weight (hg -> kg)
    - Engineered 4 features: total_stats, bmi, power_tier, unit conversions
    - Removed {rows_before - rows_after} incomplete rows

  LOAD:
    - Output    : pokemon_etl.csv
    - Final     : {df.shape[0]} rows x {df.shape[1]} columns

  ERROR HANDLING:
    - Connection errors  (no internet)
    - Timeouts           (API too slow)
    - HTTP errors        (4xx / 5xx responses)
    - Unexpected errors  (catch-all)
""")

# Quick data preview
print("DATA PREVIEW (Top 10):")
preview_cols = ['name', 'type_1', 'type_2', 'hp', 'attack', 'total_stats', 'power_tier']
print(df[preview_cols].head(10).to_string(index=False))

print(f"\nSTATISTICS:")
stat_cols = ['hp', 'attack', 'defense', 'speed', 'total_stats', 'weight_kg', 'height_m']
print(df[stat_cols].describe().round(2).to_string())

print("\n" + "=" * 60)
print("PART B COMPLETE!")
print("=" * 60)

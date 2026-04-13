# Week 2: EDA Notebook + Mini ETL Pipeline

## Part A — Exploratory Data Analysis: Hyper Cars 2019

**Dataset:** Hyper Cars 2019 (Kaggle)

### What it does:
1. **Loads & cleans** the raw dataset (fixes column names, data types, missing values)
2. **Produces 5 charts** with written insights:
   - Chart 1: Horsepower by Car
   - Chart 2: Cost vs Horsepower
   - Chart 3: Top Speed Distribution
   - Chart 4: Price Per Horsepower
   - Chart 5: Speed Category Breakdown
3. **Key Findings** summarising what was learned

### Files:
| File | Description |
|------|-------------|
| `week2_data_cleaning.py` | Data cleaning script |
| `week2_part_a_eda.py` | EDA script (5 charts + insights + key findings) |
| `Hyper Cars 2019.csv` | Original dataset |
| `hypercars_cleaned.csv` | Cleaned output |
| `charts/` | 5 chart images (PNG) |

### How to run:
```bash
python week2_data_cleaning.py
python week2_part_a_eda.py
```

---

## Part B — Mini ETL Pipeline: PokeAPI

**Source:** [PokeAPI](https://pokeapi.co/api/v2/pokemon?limit=100) (free, no API key needed)

### What it does:
1. **Extract** — Fetches data for 100 Pokemon from the PokeAPI
2. **Transform** — Parses nested JSON, cleans missing values, engineers features (total_stats, BMI, power_tier)
3. **Load** — Saves clean DataFrame to CSV

### Error handling:
- Connection errors (no internet)
- Timeouts (API too slow)
- HTTP errors (4xx / 5xx)

### Files:
| File | Description |
|------|-------------|
| `week2_part_b_etl.py` | ETL pipeline script |
| `pokemon_etl.csv` | ETL output |

### How to run:
```bash
python week2_part_b_etl.py
```

---

## Requirements
```
pip install pandas numpy matplotlib requests
```

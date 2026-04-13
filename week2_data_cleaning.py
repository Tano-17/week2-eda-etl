"""
Week 2 Project: Data Cleaning - Hyper Cars 2019
"""

import os
import sys
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')  # Suppress warnings

# Fix Unicode (emoji) output on Windows terminals
sys.stdout.reconfigure(encoding='utf-8')

print("="*60)
print("DATA CLEANING: HYPER CARS 2019")
print("="*60)

# Load the data
df = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Hyper Cars 2019.csv'))
print(f"\n📂 Original dataset: {df.shape[0]} rows, {df.shape[1]} columns")

# ====================
# STEP 1: FIX COLUMN NAMES
# ====================
print("\n" + "="*60)
print("STEP 1: FIXING COLUMN NAMES")
print("="*60)

# Capture raw names BEFORE stripping so the print is accurate
raw_columns = df.columns.tolist()
df.columns = df.columns.str.strip()
print(f"\n❌ Old column names: {raw_columns}")

# Manual column renaming - validate count first to avoid silent misalignment
expected_cols = ['Car_Name', 'Displacement', 'Engine', 'hp', 'Transmission', 'Top_Speed', 'Cost']
if len(df.columns) != len(expected_cols):
    raise ValueError(f"Expected {len(expected_cols)} columns, but CSV has {len(df.columns)}: {df.columns.tolist()}")
df.columns = expected_cols

print(f"✅ New column names: {df.columns.tolist()}")

# ====================
# STEP 2: FIX DATA TYPES  
# ====================
print("\n" + "="*60)
print("STEP 2: FIXING DATA TYPES")
print("="*60)

# Always convert to numeric - strips units and commas, coercing bad values to NaN
# (dtype == 'object' check is unreliable in newer pandas which uses StringDtype)
df['Cost'] = pd.to_numeric(
    df['Cost'].astype(str).str.replace(',', '').str.replace(' ', ''), errors='coerce'
)
df['hp'] = pd.to_numeric(
    df['hp'].astype(str).str.extract(r'(\d+\.?\d*)')[0], errors='coerce'
)
df['Top_Speed'] = pd.to_numeric(
    df['Top_Speed'].astype(str).str.extract(r'(\d+\.?\d*)')[0], errors='coerce'
)

print(f"✅ Data types fixed")
print(df.dtypes)

# ====================
# STEP 3: HANDLE MISSING VALUES
# ====================
print("\n" + "="*60)
print("STEP 3: HANDLING MISSING VALUES")
print("="*60)

print(f"\n❌ Missing values:")
print(df.isnull().sum())

# Fill missing values
df = df.copy()  # Avoid chained assignment warnings

df.loc[df['hp'].isnull(), 'hp'] = df['hp'].median()
df.loc[df['Transmission'].isnull(), 'Transmission'] = df['Transmission'].mode()[0]
df.loc[df['Top_Speed'].isnull(), 'Top_Speed'] = df['Top_Speed'].median()
df.loc[df['Cost'].isnull(), 'Cost'] = df['Cost'].median()  # Fix: fill Cost NaN (caused by bad strings in pd.to_numeric)

print(f"\n✅ All missing values filled!")
print(df.isnull().sum())

# ====================
# STEP 4: FEATURE ENGINEERING
# ====================
print("\n" + "="*60)
print("STEP 4: CREATING NEW FEATURES")
print("="*60)

df['Price_Per_HP'] = (df['Cost'] / df['hp']).round(2)
df['Is_Expensive'] = df['Cost'] > df['Cost'].median()
df['Speed_Category'] = pd.cut(df['Top_Speed'],
                               bins=[0, 220, 250, float('inf')],  # Fix: use inf so speeds >300 aren't dropped as NaN
                               labels=['Fast', 'Very Fast', 'Insanely Fast'])

print("✅ 3 new features created!")

# ====================
# STEP 5: FINAL RESULTS
# ====================
print("\n" + "="*60)
print("CLEANED DATASET")
print("="*60)

print(f"\n📊 Shape: {df.shape}")
print(f"✅ Zero missing values: {df.isnull().sum().sum() == 0}")

print("\n🔍 Cleaned data preview:")
print(df[['Car_Name', 'hp', 'Top_Speed', 'Cost', 'Price_Per_HP']].head())

print("\n📈 Statistics:")
print(df[['hp', 'Top_Speed', 'Cost']].describe())

# Save
df.to_csv('hypercars_cleaned.csv', index=False)
print("\n💾 Saved: hypercars_cleaned.csv")

print("\n" + "="*60)
print("✅ CLEANING COMPLETE! Ready for visualizations!")
print("="*60)
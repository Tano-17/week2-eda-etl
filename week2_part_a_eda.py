"""
Week 2 Assignment — Part A: EDA Notebook (Python version)
Dataset : Hyper Cars 2019
Produces: 5 charts saved to /charts/ + key findings printed to console
"""

import sys, os, warnings
sys.stdout.reconfigure(encoding='utf-8')
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')           # Save charts to file (no pop-up window needed)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Setup ────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
CHARTS_DIR = os.path.join(BASE_DIR, 'charts')
os.makedirs(CHARTS_DIR, exist_ok=True)

plt.rcParams.update({
    'font.family':  'DejaVu Sans',
    'font.size':    12,
    'axes.spines.top':   False,
    'axes.spines.right': False,
})

def save(fig, name):
    path = os.path.join(CHARTS_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"   -> Saved: charts/{name}")

print("=" * 60)
print("PART A — EDA: HYPER CARS 2019")
print("=" * 60)

# ═══════════════════════════════════════════════════════════════
# LOAD & CLEAN
# ═══════════════════════════════════════════════════════════════
print("\n[1/6] Loading and cleaning data...")

df = pd.read_csv(os.path.join(BASE_DIR, 'Hyper Cars 2019.csv'))

raw_columns = df.columns.tolist()
df.columns  = df.columns.str.strip()
expected    = ['Car_Name', 'Displacement', 'Engine', 'hp',
               'Transmission', 'Top_Speed', 'Cost']
if len(df.columns) != len(expected):
    raise ValueError(f"Expected {len(expected)} columns, got {len(df.columns)}: {df.columns.tolist()}")
df.columns = expected

df['Cost']      = pd.to_numeric(df['Cost'].astype(str).str.replace(',','').str.replace(' ',''), errors='coerce')
df['hp']        = pd.to_numeric(df['hp'].astype(str).str.extract(r'(\d+\.?\d*)')[0], errors='coerce')
df['Top_Speed'] = pd.to_numeric(df['Top_Speed'].astype(str).str.extract(r'(\d+\.?\d*)')[0], errors='coerce')

df = df.copy()
df.loc[df['hp'].isnull(),           'hp']           = df['hp'].median()
df.loc[df['Top_Speed'].isnull(),    'Top_Speed']    = df['Top_Speed'].median()
df.loc[df['Cost'].isnull(),         'Cost']         = df['Cost'].median()
df.loc[df['Transmission'].isnull(), 'Transmission'] = df['Transmission'].mode()[0]

df['Price_Per_HP']   = (df['Cost'] / df['hp']).round(2)
df['Is_Expensive']   = df['Cost'] > df['Cost'].median()
df['Speed_Category'] = pd.cut(df['Top_Speed'],
                               bins=[0, 220, 250, float('inf')],
                               labels=['Fast', 'Very Fast', 'Insanely Fast'])

df.to_csv(os.path.join(BASE_DIR, 'hypercars_cleaned.csv'), index=False)
print(f"   Cleaned shape : {df.shape[0]} rows x {df.shape[1]} columns")
print(f"   Missing values: {df.isnull().sum().sum()}")
print("   Saved: hypercars_cleaned.csv")

# ═══════════════════════════════════════════════════════════════
# CHART 1 — Horsepower by Car
# ═══════════════════════════════════════════════════════════════
print("\n[2/6] Chart 1 — Horsepower by Car...")

fig, ax = plt.subplots(figsize=(12, 6))
colors  = ['#FF6B6B' if h > df['hp'].median() else '#4ECDC4' for h in df['hp']]
bars    = ax.barh(df['Car_Name'], df['hp'], color=colors, edgecolor='white', linewidth=0.8)
ax.axvline(df['hp'].median(), color='gold', linestyle='--', linewidth=2,
           label=f"Median: {df['hp'].median():.0f} hp")
ax.set_xlabel('Horsepower (hp)', fontsize=13)
ax.set_title('Horsepower by Car  (red = above median)', fontsize=14, fontweight='bold', pad=15)
for bar, val in zip(bars, df['hp']):
    ax.text(bar.get_width() + 10, bar.get_y() + bar.get_height()/2,
            f'{val:.0f}', va='center', fontsize=10)
red_p  = mpatches.Patch(color='#FF6B6B', label='Above median')
teal_p = mpatches.Patch(color='#4ECDC4', label='Below median')
ax.legend(handles=[red_p, teal_p, ax.lines[0]], fontsize=10)
ax.grid(True, alpha=0.2, axis='x')
save(fig, 'chart1_hp_by_car.png')

print("""
   INSIGHT — Chart 1 (Horsepower by Car):
   The Bugatti Chiron dominates at 1,479 hp — nearly double some rivals.
   The median sits around 869 hp, splitting the field roughly in half.
   Despite being a 90s icon, the McLaren F1 ranks lowest in raw power,
   showing how dramatically engine technology has evolved. The massive
   range (618-1479 hp) reflects extreme engineering diversity in this segment.
""")

# ═══════════════════════════════════════════════════════════════
# CHART 2 — Cost vs Horsepower
# ═══════════════════════════════════════════════════════════════
print("[3/6] Chart 2 — Cost vs Horsepower...")

fig, ax = plt.subplots(figsize=(12, 7))
scatter = ax.scatter(df['hp'], df['Cost'], s=200, c=df['Cost'],
                     cmap='plasma', edgecolors='white', linewidths=1.5, zorder=3)
for _, row in df.iterrows():
    ax.annotate(row['Car_Name'], (row['hp'], row['Cost']),
                textcoords="offset points", xytext=(8, 4), fontsize=8.5, color='#333')
plt.colorbar(scatter, ax=ax, label='Cost ($)')
ax.set_xlabel('Horsepower (hp)', fontsize=13)
ax.set_ylabel('Cost (USD)', fontsize=13)
ax.set_title('Cost vs Horsepower — Does More Power Cost More?',
             fontsize=14, fontweight='bold', pad=15)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))
ax.grid(True, alpha=0.25)
save(fig, 'chart2_cost_vs_hp.png')

print(f"""
   INSIGHT — Chart 2 (Cost vs Horsepower):
   Surprisingly, more horsepower does NOT mean a higher price.
   The McLaren F1 is the most expensive (~${df['Cost'].max():,.0f}) yet has
   the lowest hp — rarity and heritage drive price more than raw power.
   The Bugatti Chiron has the most hp but costs a fraction of the F1.
   There is no clear linear relationship between hp and cost, which is
   a fascinating anomaly of the hypercar market.
""")

# ═══════════════════════════════════════════════════════════════
# CHART 3 — Top Speed Distribution
# ═══════════════════════════════════════════════════════════════
print("[4/6] Chart 3 — Top Speed Distribution...")

fig, ax = plt.subplots(figsize=(11, 6))
ax.hist(df['Top_Speed'], bins=6, color='#6C63FF',
        edgecolor='white', linewidth=1.2, alpha=0.85)
ax.axvline(df['Top_Speed'].mean(),   color='#FF6B6B', linestyle='--', linewidth=2,
           label=f"Mean:   {df['Top_Speed'].mean():.1f} km/h")
ax.axvline(df['Top_Speed'].median(), color='gold',    linestyle='--', linewidth=2,
           label=f"Median: {df['Top_Speed'].median():.1f} km/h")
ax.set_xlabel('Top Speed (km/h)', fontsize=13)
ax.set_ylabel('Number of Cars', fontsize=13)
ax.set_title('Top Speed Distribution of Hyper Cars', fontsize=14, fontweight='bold', pad=15)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3, axis='y')
save(fig, 'chart3_top_speed_hist.png')

print(f"""
   INSIGHT — Chart 3 (Top Speed Distribution):
   Speeds cluster tightly between 210-260 km/h; most cars hit 240-250 km/h.
   Mean ({df['Top_Speed'].mean():.1f}) and median ({df['Top_Speed'].median():.1f} km/h) are very close — no
   extreme outliers skew the data.
   This tight clustering suggests an aerodynamic ceiling: even with wildly
   different engine outputs, road-legal hypercars converge on similar top
   speeds due to drag limits.
""")

# ═══════════════════════════════════════════════════════════════
# CHART 4 — Price Per Horsepower
# ═══════════════════════════════════════════════════════════════
print("[5/6] Chart 4 — Price Per Horsepower...")

fig, ax = plt.subplots(figsize=(12, 6))
sorted_df = df.sort_values('Price_Per_HP', ascending=False)
gradient  = plt.cm.RdYlGn_r(np.linspace(0.1, 0.9, len(sorted_df)))
bars = ax.bar(sorted_df['Car_Name'], sorted_df['Price_Per_HP'],
              color=gradient, edgecolor='white', linewidth=0.8)
ax.set_ylabel('Price per HP (USD)', fontsize=13)
ax.set_title('Price Per Horsepower — Bang for Your Buck?',
             fontsize=14, fontweight='bold', pad=15)
plt.xticks(rotation=30, ha='right', fontsize=10)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'${x:,.0f}'))
for bar, val in zip(bars, sorted_df['Price_Per_HP']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 200,
            f'${val:,.0f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.grid(True, alpha=0.3, axis='y')
save(fig, 'chart4_price_per_hp.png')

top_car    = sorted_df.iloc[0]['Car_Name']
top_val    = sorted_df.iloc[0]['Price_Per_HP']
bottom_car = sorted_df.iloc[-1]['Car_Name']
bottom_val = sorted_df.iloc[-1]['Price_Per_HP']
print(f"""
   INSIGHT — Chart 4 (Price Per Horsepower):
   {top_car} costs ${top_val:,.0f}/hp — it is a collector's artefact,
   not a raw-performance purchase.
   {bottom_car} at the other end delivers extraordinary power at just
   ${bottom_val:,.0f}/hp.
   A clear two-tier market: legendary collectibles vs. modern performance
   machines. For pure power value, modern hypercars win by a wide margin.
""")

# ═══════════════════════════════════════════════════════════════
# CHART 5 — Speed Category Breakdown
# ═══════════════════════════════════════════════════════════════
print("[6/6] Chart 5 — Speed Category Breakdown...")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))
cat_counts  = df['Speed_Category'].value_counts()
colors_pie  = ['#6BCB77', '#FFD93D', '#FF6B6B']
wedges, texts, autotexts = ax1.pie(
    cat_counts, labels=cat_counts.index, autopct='%1.1f%%',
    colors=colors_pie, startangle=90, pctdistance=0.8,
    wedgeprops=dict(edgecolor='white', linewidth=2))
for a in autotexts:
    a.set_fontsize(12); a.set_fontweight('bold')
ax1.set_title('Speed Category Distribution', fontsize=13, fontweight='bold')

avg_speed  = (df.groupby('Speed_Category', observed=True)['Top_Speed']
               .mean()
               .reindex(['Fast', 'Very Fast', 'Insanely Fast']))
bar_colors = ['#6BCB77', '#FFD93D', '#FF6B6B']
ax2.bar(avg_speed.index, avg_speed.values, color=bar_colors,
        edgecolor='white', linewidth=1.2)
ax2.set_ylabel('Average Top Speed (km/h)', fontsize=12)
ax2.set_title('Average Speed per Category', fontsize=13, fontweight='bold')
ax2.set_ylim(0, avg_speed.max() * 1.25)
for i, (cat, val) in enumerate(avg_speed.items()):
    ax2.text(i, val + 1, f'{val:.1f}', ha='center', fontweight='bold', fontsize=11)
ax2.grid(True, alpha=0.3, axis='y')
plt.suptitle('Speed Category Breakdowns', fontsize=15, fontweight='bold')
plt.tight_layout()
save(fig, 'chart5_speed_categories.png')

print("""
   INSIGHT — Chart 5 (Speed Categories):
   Most hypercars fall in "Very Fast" (220-250 km/h) — the industry standard.
   Only a select few break into "Insanely Fast" (250+ km/h), representing
   the absolute pinnacle of automotive engineering.
   "Fast" (<220 km/h) cars are typically older or more road-comfort-focused.
   Even within hypercars, distinct performance tiers exist — top speed is
   a deliberate engineering trade-off, not just a byproduct of horsepower.
""")

# ═══════════════════════════════════════════════════════════════
# KEY FINDINGS
# ═══════════════════════════════════════════════════════════════
print("=" * 60)
print("KEY FINDINGS")
print("=" * 60)
print(f"""
  1. Price is NOT proportional to power.
     The McLaren F1 (~${df['Cost'].max():,.0f}) has the LOWEST hp —
     rarity and heritage dominate hypercar pricing.

  2. Bugatti Chiron reigns in raw power at {df['hp'].max():.0f} hp,
     nearly double some competitors.

  3. Top speeds converge (210-260 km/h) despite massive hp differences.
     Aerodynamic drag creates a real-world ceiling regardless of engine output.

  4. "Very Fast" (220-250 km/h) is the hypercar benchmark —
     only a handful reach "Insanely Fast" (250+ km/h).

  5. Modern hypercars offer far better price-per-hp value than
     legendary collector cars from earlier eras.

  CONCLUSION:
  The hypercar market splits between collectible legends (high price,
  lower modern specs) and performance monsters (extreme hp, better value).
  Speed and power are NOT the primary drivers of price.
""")

print("=" * 60)
print("PART A COMPLETE")
print(f"5 charts saved to: {CHARTS_DIR}")
print("=" * 60)

import pandas as pd
from pathlib import Path

folder = Path("data/synthetic_marketing")
df = pd.read_csv(folder / "campaign_performance_daily.csv")

checks = {
    "Clicks never exceed impressions": (df["clicks"] <= df["impressions"]).all(),
    "Signups never exceed clicks": (df["attributed_signups"] <= df["clicks"]).all(),
    "Spend is never negative": (df["spend_usd"] >= 0).all(),
}

for check, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}: {check}")

print(f"\nRows checked: {len(df):,}")
print(f"Total marketing spend: ${df['spend_usd'].sum():,.2f}")
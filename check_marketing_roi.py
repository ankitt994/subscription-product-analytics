import pandas as pd
from pathlib import Path

folder = Path("data/synthetic_marketing")
data_folder = Path("Data")

# Load datasets
campaigns = pd.read_csv(folder / "campaign_performance_daily.csv")
attribution = pd.read_csv(folder / "user_campaign_attribution.csv")
payments = pd.read_csv(data_folder / "payments.csv")

# Convert dates
campaigns["report_date"] = pd.to_datetime(campaigns["report_date"])
attribution["attribution_date"] = pd.to_datetime(attribution["attribution_date"])
payments["payment_date"] = pd.to_datetime(payments["payment_date"])

# Total campaign spend
spend = campaigns.groupby("campaign_id")["spend_usd"].sum()

# Keep users assigned to paid-media campaigns
paid_users = attribution[
    attribution["campaign_id"].notna()
    & attribution["revenue_eligible_30d"].astype(str).str.lower().eq("true")
].copy()

# Join users with their payments
revenue_data = paid_users.merge(payments, on="user_id", how="left")

# Include payments within 30 days of attribution
revenue_data = revenue_data[
    (revenue_data["payment_date"] >= revenue_data["attribution_date"])
    & (revenue_data["payment_date"] < revenue_data["attribution_date"] + pd.Timedelta(days=30))
]

# Revenue by campaign
revenue = revenue_data.groupby("campaign_id")["amount"].sum()

# Combine spend and revenue
result = pd.concat(
    [spend.rename("marketing_spend"), revenue.rename("revenue_30d")],
    axis=1
).fillna(0)

result["revenue_30d"] = result["revenue_30d"].round(2)
result["roas"] = (result["revenue_30d"] / result["marketing_spend"]).round(2)
result["revenue_minus_spend"] = (
    result["revenue_30d"] - result["marketing_spend"]
).round(2)

print(result.to_string())
print("\nTOTALS")
print("Marketing spend: $", round(result["marketing_spend"].sum(), 2))
print("30-day revenue: $", round(result["revenue_30d"].sum(), 2))
print("Revenue minus spend: $", round(result["revenue_minus_spend"].sum(), 2))

import pandas as pd
from pathlib import Path

folder = Path("data/synthetic_marketing")

files = {
    "campaigns": "marketing_campaigns.csv",
    "daily_performance": "campaign_performance_daily.csv",
    "user_attribution": "user_campaign_attribution.csv",
    "assumptions": "synthetic_marketing_assumptions.csv",
}

data = {}

print("=" * 65)
print("SYNTHETIC MARKETING DATA AUDIT")
print("=" * 65)

# 1. Basic inspection of all four files
for name, filename in files.items():
    df = pd.read_csv(folder / filename)
    data[name] = df

    print(f"\n{'=' * 65}")
    print(f"{name.upper()}")
    print("=" * 65)

    print("Rows:", len(df))
    print("Columns:", list(df.columns))
    print("\nMissing values:")
    print(df.isnull().sum().to_string())

    print("\nExact duplicate rows:", df.duplicated().sum())

    print("\nSample records:")
    print(df.head(3).to_string(index=False))


# 2. Campaign performance validation
perf = data["daily_performance"]

print("\n" + "=" * 65)
print("CAMPAIGN PERFORMANCE CHECKS")
print("=" * 65)

checks = {
    "Clicks do not exceed impressions":
        (perf["clicks"] <= perf["impressions"]).all(),

    "Signups do not exceed clicks":
        (perf["attributed_signups"] <= perf["clicks"]).all(),

    "Spend is non-negative":
        (perf["spend_usd"] >= 0).all(),

    "Impressions are non-negative":
        (perf["impressions"] >= 0).all(),

    "Clicks are non-negative":
        (perf["clicks"] >= 0).all(),

    "Signups are non-negative":
        (perf["attributed_signups"] >= 0).all(),
}

for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'}: {name}")

print("\nTotal impressions:", f"{perf['impressions'].sum():,}")
print("Total clicks:", f"{perf['clicks'].sum():,}")
print("Total signups:", f"{perf['attributed_signups'].sum():,}")
print("Total spend:", f"${perf['spend_usd'].sum():,.2f}")

# Check duplicate campaign-date combinations
if {"campaign_id", "report_date"}.issubset(perf.columns):
    print(
        "\nDuplicate campaign-date combinations:",
        perf.duplicated(["campaign_id", "report_date"]).sum()
    )


# 3. Campaign ID consistency
campaigns = data["campaigns"]
attribution = data["user_attribution"]

print("\n" + "=" * 65)
print("CAMPAIGN ID CONSISTENCY")
print("=" * 65)

if "campaign_id" in campaigns.columns:
    print(
        "Duplicate campaign IDs:",
        campaigns["campaign_id"].duplicated().sum()
    )

    valid_campaigns = set(campaigns["campaign_id"].dropna())

    for name, df in [
        ("Daily performance", perf),
        ("User attribution", attribution)
    ]:
        if "campaign_id" in df.columns:
            used_ids = set(df["campaign_id"].dropna())
            unmatched = used_ids - valid_campaigns

            print(f"{name} unmatched campaign IDs:", len(unmatched))
            if unmatched:
                print("Examples:", list(unmatched)[:5])


# 4. User attribution checks
print("\n" + "=" * 65)
print("USER ATTRIBUTION CHECKS")
print("=" * 65)

if "user_id" in attribution.columns:
    print("Attribution rows:", len(attribution))
    print("Unique users:", attribution["user_id"].nunique())
    print("Duplicate user IDs:", attribution["user_id"].duplicated().sum())

if "attribution_status" in attribution.columns:
    print("\nAttribution status counts:")
    print(attribution["attribution_status"].value_counts(dropna=False).to_string())

if "acquisition_channel" in attribution.columns:
    print("\nAcquisition channel counts:")
    print(attribution["acquisition_channel"].value_counts(dropna=False).to_string())

if "revenue_eligible_30d" in attribution.columns:
    print("\n30-day revenue eligibility:")
    print(attribution["revenue_eligible_30d"].value_counts(dropna=False).to_string())


# 5. Assumptions inspection
assumptions = data["assumptions"]

print("\n" + "=" * 65)
print("SYNTHETIC ASSUMPTIONS")
print("=" * 65)

print(assumptions.to_string(index=False))

for col in [
    "assumed_target_ctr",
    "assumed_click_to_signup_rate",
    "assumed_cpc_usd"
]:
    if col in assumptions.columns:
        print(f"\n{col} range:")
        print(assumptions[col].describe().to_string())

print("\n" + "=" * 65)
print("AUDIT INSPECTION COMPLETE")
print("=" * 65)

print("============================================================================================================================================================================================================================================================")

# 6. Deeper reconciliation and business logic checks

print("\n" + "=" * 65)
print("DEEP MARKETING DATA VALIDATION")
print("=" * 65)

users = pd.read_csv("Data/users.csv")

# Parse dates
users["signup_date"] = pd.to_datetime(
    users["signup_date"], format="%m/%d/%y"
)

campaigns["campaign_start_date"] = pd.to_datetime(
    campaigns["campaign_start_date"]
)
campaigns["campaign_end_date"] = pd.to_datetime(
    campaigns["campaign_end_date"]
)

perf["report_date"] = pd.to_datetime(perf["report_date"])
attribution["attribution_date"] = pd.to_datetime(
    attribution["attribution_date"]
)

# A. Campaign date validation
print("\nA. CAMPAIGN DATE VALIDATION")

print(
    "Campaigns with start date after end date:",
    (campaigns["campaign_start_date"] >
     campaigns["campaign_end_date"]).sum()
)

daily_check = perf.merge(
    campaigns[["campaign_id", "campaign_start_date", "campaign_end_date"]],
    on="campaign_id",
    how="left"
)

outside_daily_dates = ~daily_check["report_date"].between(
    daily_check["campaign_start_date"],
    daily_check["campaign_end_date"]
)

print("Daily records outside campaign dates:", outside_daily_dates.sum())

# B. Attribution date and channel validation
print("\nB. USER ATTRIBUTION VALIDATION")

user_check = attribution.merge(
    users[["user_id", "signup_date"]],
    on="user_id",
    how="left",
    validate="one_to_one"
)

print(
    "Attribution dates different from signup dates:",
    (user_check["attribution_date"] != user_check["signup_date"]).sum()
)

campaign_check = attribution.merge(
    campaigns[["campaign_id", "acquisition_channel",
               "campaign_start_date", "campaign_end_date"]],
    on="campaign_id",
    how="left"
)

assigned = campaign_check[campaign_check["campaign_id"].notna()]

print(
    "Assigned users with channel mismatch:",
    (assigned["acquisition_channel_x"] !=
     assigned["acquisition_channel_y"]).sum()
)

outside_attribution_dates = ~assigned["attribution_date"].between(
    assigned["campaign_start_date"],
    assigned["campaign_end_date"]
)

print(
    "Assigned users outside campaign dates:",
    outside_attribution_dates.sum()
)

# C. 30-day revenue eligibility validation
print("\nC. REVENUE ELIGIBILITY VALIDATION")

expected_eligibility = user_check["signup_date"].between(
    pd.Timestamp("2024-01-15"),
    pd.Timestamp("2024-12-16")
)

print(
    "Eligibility flag mismatches:",
    (user_check["revenue_eligible_30d"] !=
     expected_eligibility).sum()
)

print(
    "Revenue window values other than 30 days:",
    (attribution["revenue_window_days"] != 30).sum()
)

# D. Reconcile daily campaign signups with assigned users
print("\nD. CAMPAIGN SIGNUP RECONCILIATION")

daily_totals = perf.groupby("campaign_id").agg(
    daily_signups=("attributed_signups", "sum"),
    impressions=("impressions", "sum"),
    clicks=("clicks", "sum"),
    spend=("spend_usd", "sum")
)

user_totals = (
    attribution.dropna(subset=["campaign_id"])
    .groupby("campaign_id")
    .size()
    .rename("assigned_users")
)

reconciliation = daily_totals.join(user_totals, how="outer").fillna(0)

reconciliation["signup_difference"] = (
    reconciliation["daily_signups"] -
    reconciliation["assigned_users"]
)

print(reconciliation.to_string())

print(
    "\nCampaign signup reconciliation mismatches:",
    (reconciliation["signup_difference"] != 0).sum()
)

# E. Actual generated rates compared with assumptions
print("\nE. GENERATED PERFORMANCE VS ASSUMPTIONS")

perf_with_channel = perf.merge(
    campaigns[["campaign_id", "acquisition_channel"]],
    on="campaign_id",
    how="left"
)

channel_metrics = perf_with_channel.groupby(
    "acquisition_channel"
).agg(
    impressions=("impressions", "sum"),
    clicks=("clicks", "sum"),
    signups=("attributed_signups", "sum"),
    spend=("spend_usd", "sum")
)

channel_metrics["actual_ctr"] = (
    channel_metrics["clicks"] / channel_metrics["impressions"]
)

channel_metrics["actual_click_to_signup_rate"] = (
    channel_metrics["signups"] / channel_metrics["clicks"]
)

channel_metrics["actual_cpc"] = (
    channel_metrics["spend"] / channel_metrics["clicks"]
)

comparison = channel_metrics.reset_index().merge(
    assumptions,
    on="acquisition_channel",
    how="left"
)

print(
    comparison[
        [
            "acquisition_channel",
            "actual_ctr",
            "assumed_target_ctr",
            "actual_click_to_signup_rate",
            "assumed_click_to_signup_rate",
            "actual_cpc",
            "assumed_cpc_usd"
        ]
    ].round(4).to_string(index=False)
)

print("\nDEEP VALIDATION COMPLETE")

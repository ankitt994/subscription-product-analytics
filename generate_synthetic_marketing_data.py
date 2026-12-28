"""
Synthetic marketing-data generator for Subscription Product Analytics.

Place this script in the project root, alongside the existing data/ folder.
Expected inputs in data/:
  users.csv
  subscriptions.csv
  payments.csv

Outputs in data/synthetic_marketing/:
  marketing_campaigns.csv
  campaign_performance_daily.csv
  user_campaign_attribution.csv
  synthetic_marketing_assumptions.csv

IMPORTANT:
- Original source CSVs are read-only and are never modified.
- Campaign IDs, impressions, clicks, and spend are synthetic.
- Existing users, subscriptions, and payments are used to preserve real
  relationships inside the supplied synthetic product dataset.
"""

from pathlib import Path
import math
import sys

import numpy as np
import pandas as pd


RANDOM_SEED = 20261227
REVENUE_WINDOW_DAYS = 30

# Explicit illustrative assumptions, not observed platform benchmarks.
# CPC is expressed in the same assumed USD currency as subscription prices.
CHANNEL_ASSUMPTIONS = {
    "Paid Search": {
        "platform": "Google Ads (simulated)",
        "target_ctr": 0.040,
        "click_to_signup_rate": 0.120,
        "cpc_usd": 0.80,
    },
    "Social": {
        "platform": "Meta Ads (simulated)",
        "target_ctr": 0.020,
        "click_to_signup_rate": 0.080,
        "cpc_usd": 0.45,
    },
}


def parse_dates(series: pd.Series, column_name: str) -> pd.Series:
    """Parse the date formats used in the source CSVs without guessing silently."""
    raw = series.astype("string").str.strip()
    parsed = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")

    for fmt in ("%m/%d/%y", "%m/%d/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        candidate = pd.to_datetime(raw, format=fmt, errors="coerce")
        parsed = parsed.fillna(candidate)

    if parsed.isna().any():
        examples = raw[parsed.isna()].head(5).tolist()
        raise ValueError(
            f"Could not parse all values in {column_name}. "
            f"Unparsed examples: {examples}"
        )
    return parsed.dt.normalize()


def require_columns(df: pd.DataFrame, required: set, file_name: str) -> None:
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{file_name} is missing required columns: {sorted(missing)}")


def main() -> None:
    project_root = Path(__file__).resolve().parent
    input_dir = project_root / "data"
    output_dir = input_dir / "synthetic_marketing"
    output_dir.mkdir(parents=True, exist_ok=True)

    users_path = input_dir / "users.csv"
    subscriptions_path = input_dir / "subscriptions.csv"
    payments_path = input_dir / "payments.csv"

    for path in (users_path, subscriptions_path, payments_path):
        if not path.exists():
            raise FileNotFoundError(
                f"Missing {path.name}. Expected it here: {path}\n"
                "Put this script in your project root and keep the original "
                "CSV files inside the data/ folder."
            )

    users = pd.read_csv(users_path)
    subscriptions = pd.read_csv(subscriptions_path)
    payments = pd.read_csv(payments_path)

    require_columns(
        users,
        {"user_id", "signup_date", "acquisition_channel"},
        "users.csv",
    )
    require_columns(
        subscriptions,
        {"user_id", "status"},
        "subscriptions.csv",
    )
    require_columns(
        payments,
        {"payment_id", "user_id", "payment_date", "amount"},
        "payments.csv",
    )

    # Normalize IDs and dates.
    users["user_id"] = pd.to_numeric(users["user_id"], errors="raise").astype("int64")
    subscriptions["user_id"] = pd.to_numeric(
        subscriptions["user_id"], errors="raise"
    ).astype("int64")
    payments["user_id"] = pd.to_numeric(
        payments["user_id"], errors="raise"
    ).astype("int64")
    payments["payment_id"] = pd.to_numeric(
        payments["payment_id"], errors="raise"
    ).astype("int64")

    users["signup_date"] = parse_dates(users["signup_date"], "users.signup_date")
    payments["payment_date"] = parse_dates(
        payments["payment_date"], "payments.payment_date"
    )
    payments["amount"] = pd.to_numeric(payments["amount"], errors="raise")

    # Structural checks: stop rather than create misleading joins.
    if users["user_id"].duplicated().any():
        raise ValueError("users.csv contains duplicate user_id values.")
    if subscriptions["user_id"].duplicated().any():
        raise ValueError(
            "subscriptions.csv has multiple rows per user. "
            "This generator was designed for the audited one-subscription-per-user dataset."
        )
    if payments["payment_id"].duplicated().any():
        raise ValueError("payments.csv contains duplicate payment_id values.")
    if payments["amount"].isna().any() or (payments["amount"] <= 0).any():
        raise ValueError("payments.csv contains missing or non-positive amounts.")

    user_ids = set(users["user_id"])
    for table_name, frame in (
        ("subscriptions", subscriptions),
        ("payments", payments),
    ):
        unknown = set(frame["user_id"]) - user_ids
        if unknown:
            raise ValueError(
                f"{table_name} contains user_ids absent from users.csv. "
                f"Examples: {list(sorted(unknown))[:5]}"
            )

    # Check the known relationship between paid subscription statuses and payments.
    paid_statuses = {"active", "churned"}
    paid_subscription_users = set(
        subscriptions.loc[
            subscriptions["status"].astype(str).str.lower().isin(paid_statuses),
            "user_id",
        ]
    )
    payment_users = set(payments["user_id"])

    if payment_users - paid_subscription_users:
        raise ValueError(
            "Some payment users do not have an active/churned subscription. "
            "Review source data before generating marketing data."
        )
    if paid_subscription_users - payment_users:
        raise ValueError(
            "Some active/churned subscribers have no payment records. "
            "Review source data before generating marketing data."
        )

    # Use the actual payment coverage to define a fully observable 30-day cohort.
    # A signup must occur on/after the first available payment date and no later
    # than 30 days before the last available payment date.
    payment_min = payments["payment_date"].min()
    payment_max = payments["payment_date"].max()
    cohort_start = payment_min
    cohort_end = payment_max - pd.Timedelta(days=REVENUE_WINDOW_DAYS)

    if cohort_end < cohort_start:
        raise ValueError("Payment date coverage is too short for a 30-day revenue window.")

    users["acquisition_channel"] = users["acquisition_channel"].astype(str).str.strip()
    users["is_30d_revenue_eligible"] = users["signup_date"].between(
        cohort_start, cohort_end, inclusive="both"
    )

    # Create quarterly campaign definitions for the two paid-media channels.
    quarter_windows = [
        ("Q1", pd.Timestamp("2024-01-01"), pd.Timestamp("2024-03-31")),
        ("Q2", pd.Timestamp("2024-04-01"), pd.Timestamp("2024-06-30")),
        ("Q3", pd.Timestamp("2024-07-01"), pd.Timestamp("2024-09-30")),
        ("Q4", pd.Timestamp("2024-10-01"), pd.Timestamp("2024-12-31")),
    ]

    campaign_rows = []
    campaign_lookup = {}
    for channel, assumptions in CHANNEL_ASSUMPTIONS.items():
        for quarter, quarter_start, quarter_end in quarter_windows:
            start = max(quarter_start, cohort_start)
            end = min(quarter_end, cohort_end)
            if start > end:
                continue
            campaign_id = (
                "PS" if channel == "Paid Search" else "SOC"
            ) + f"_2024_{quarter}"
            campaign_lookup[(channel, quarter)] = campaign_id
            campaign_rows.append(
                {
                    "campaign_id": campaign_id,
                    "campaign_name": f"{channel} Subscription Acquisition {quarter} 2024",
                    "acquisition_channel": channel,
                    "platform": assumptions["platform"],
                    "campaign_objective": "New subscription acquisition",
                    "campaign_start_date": start.date().isoformat(),
                    "campaign_end_date": end.date().isoformat(),
                    "currency": "USD (assumed)",
                    "data_origin": "synthetic",
                }
            )

    campaigns = pd.DataFrame(campaign_rows)

    def quarter_for_date(date_value: pd.Timestamp) -> str:
        return f"Q{((date_value.month - 1) // 3) + 1}"

    attribution = users[
        ["user_id", "signup_date", "acquisition_channel", "is_30d_revenue_eligible"]
    ].copy()
    attribution["campaign_id"] = pd.NA
    attribution["attribution_method"] = (
        "Synthetic single-touch mapping from the existing acquisition_channel; "
        "not observed ad-click attribution"
    )
    attribution["attribution_status"] = "no_paid_media_campaign"

    for idx, row in attribution.iterrows():
        channel = row["acquisition_channel"]
        signup_date = row["signup_date"]
        if channel in CHANNEL_ASSUMPTIONS and bool(row["is_30d_revenue_eligible"]):
            quarter = quarter_for_date(signup_date)
            campaign_id = campaign_lookup.get((channel, quarter))
            if campaign_id is not None:
                attribution.at[idx, "campaign_id"] = campaign_id
                attribution.at[idx, "attribution_status"] = (
                    "synthetic_campaign_assigned_30d_cohort"
                )
        elif channel in CHANNEL_ASSUMPTIONS:
            attribution.at[idx, "attribution_status"] = (
                "paid_channel_outside_30d_revenue_cohort"
            )

    attribution = attribution.rename(
        columns={
            "signup_date": "attribution_date",
            "is_30d_revenue_eligible": "revenue_eligible_30d",
        }
    )
    attribution["attribution_date"] = attribution["attribution_date"].dt.date.astype(str)
    attribution["revenue_window_days"] = REVENUE_WINDOW_DAYS

    # Build daily campaign performance. Signups are exact counts from the
    # existing user table; impressions, clicks and spend are simulated from
    # disclosed assumptions. They are not actual platform logs.
    rng = np.random.default_rng(RANDOM_SEED)
    perf_rows = []

    eligible_paid = attribution[
        attribution["campaign_id"].notna()
    ].copy()
    eligible_paid["attribution_date"] = pd.to_datetime(
        eligible_paid["attribution_date"]
    )

    for campaign in campaign_rows:
        campaign_id = campaign["campaign_id"]
        channel = campaign["acquisition_channel"]
        assumptions = CHANNEL_ASSUMPTIONS[channel]
        start = pd.Timestamp(campaign["campaign_start_date"])
        end = pd.Timestamp(campaign["campaign_end_date"])

        daily_signups = (
            eligible_paid.loc[eligible_paid["campaign_id"] == campaign_id]
            .groupby("attribution_date")
            .size()
            .to_dict()
        )

        for report_date in pd.date_range(start, end, freq="D"):
            signups = int(daily_signups.get(report_date, 0))
            cvr_noise = rng.uniform(0.90, 1.10)
            ctr_noise = rng.uniform(0.90, 1.10)
            cpc_noise = rng.uniform(0.90, 1.10)

            if signups > 0:
                clicks = max(
                    signups,
                    int(math.ceil(signups / assumptions["click_to_signup_rate"] * cvr_noise)),
                )
            else:
                # Simulated low-volume traffic on days with no attributed signup.
                clicks = int(rng.integers(0, 16))

            if clicks > 0:
                impressions = max(
                    clicks,
                    int(math.ceil(clicks / assumptions["target_ctr"] / ctr_noise)),
                )
            else:
                impressions = 0

            spend = clicks * assumptions["cpc_usd"] * cpc_noise

            perf_rows.append(
                {
                    "campaign_id": campaign_id,
                    "report_date": report_date.date().isoformat(),
                    "impressions": impressions,
                    "clicks": clicks,
                    "spend_usd": round(spend, 2),
                    "attributed_signups": signups,
                    "data_origin": "synthetic",
                }
            )

    performance = pd.DataFrame(perf_rows)

    assumption_rows = []
    for channel, assumptions in CHANNEL_ASSUMPTIONS.items():
        assumption_rows.append(
            {
                "acquisition_channel": channel,
                "platform": assumptions["platform"],
                "assumed_target_ctr": assumptions["target_ctr"],
                "assumed_click_to_signup_rate": assumptions["click_to_signup_rate"],
                "assumed_cpc_usd": assumptions["cpc_usd"],
                "assumption_note": (
                    "Illustrative values created for this portfolio exercise; "
                    "not sourced from actual advertising accounts or market benchmarks."
                ),
            }
        )
    assumptions_df = pd.DataFrame(assumption_rows)

    # Reconciliation checks.
    expected_paid_signups = int(
        users.loc[
            users["acquisition_channel"].isin(CHANNEL_ASSUMPTIONS)
            & users["signup_date"].between(cohort_start, cohort_end, inclusive="both"),
            "user_id",
        ].nunique()
    )
    attributed_paid_signups = int(
        attribution["campaign_id"].notna().sum()
    )
    performance_paid_signups = int(performance["attributed_signups"].sum())

    if not (
        expected_paid_signups
        == attributed_paid_signups
        == performance_paid_signups
    ):
        raise AssertionError(
            "Signup reconciliation failed: "
            f"expected={expected_paid_signups}, "
            f"attribution={attributed_paid_signups}, "
            f"performance={performance_paid_signups}"
        )

    if (performance["clicks"] < performance["attributed_signups"]).any():
        raise AssertionError("Some daily campaign clicks are below attributed signups.")
    if (performance["impressions"] < performance["clicks"]).any():
        raise AssertionError("Some daily campaign impressions are below clicks.")

    outputs = {
        "marketing_campaigns.csv": campaigns,
        "campaign_performance_daily.csv": performance,
        "user_campaign_attribution.csv": attribution[
            [
                "user_id",
                "acquisition_channel",
                "campaign_id",
                "attribution_date",
                "attribution_method",
                "attribution_status",
                "revenue_eligible_30d",
                "revenue_window_days",
            ]
        ],
        "synthetic_marketing_assumptions.csv": assumptions_df,
    }

    for filename, frame in outputs.items():
        frame.to_csv(output_dir / filename, index=False)

    print("\nSynthetic marketing extension generated successfully.")
    print(f"Input users: {len(users):,}")
    print(f"Input subscriptions: {len(subscriptions):,}")
    print(f"Input payments: {len(payments):,}")
    print(f"Payment observation window: {payment_min.date()} to {payment_max.date()}")
    print(
        f"Eligible signup cohort for complete {REVENUE_WINDOW_DAYS}-day revenue: "
        f"{cohort_start.date()} to {cohort_end.date()}"
    )
    print(f"Paid-media users assigned to synthetic campaigns: {attributed_paid_signups:,}")
    print(f"Campaigns created: {len(campaigns):,}")
    print(f"Daily campaign rows: {len(performance):,}")
    print(f"\nOutput folder: {output_dir}")
    for filename, frame in outputs.items():
        print(f"  {filename}: {len(frame):,} rows")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        raise

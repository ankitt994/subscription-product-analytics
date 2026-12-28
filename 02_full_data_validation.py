
import pandas as pd
from pathlib import Path

BASE = Path("Data")

# Load original datasets
users = pd.read_csv(BASE / "users.csv")
subs = pd.read_csv(BASE / "subscriptions.csv")
events = pd.read_csv(BASE / "events.csv")
payments = pd.read_csv(BASE / "payments.csv")
experiments = pd.read_csv(BASE / "experiment_assignment.csv")

# Parse dates using the formats found in the source files
users["signup_date"] = pd.to_datetime(
    users["signup_date"], format="%m/%d/%y", errors="coerce"
)

for col in ["trial_start_date", "paid_start_date", "end_date"]:
    subs[col] = pd.to_datetime(
        subs[col], format="%m/%d/%y", errors="coerce"
    )

payments["payment_date"] = pd.to_datetime(
    payments["payment_date"], format="%Y-%m-%d", errors="coerce"
)
events["event_date"] = pd.to_datetime(
    events["event_date"], format="%Y-%m-%d", errors="coerce"
)
experiments["assignment_date"] = pd.to_datetime(
    experiments["assignment_date"], format="%Y-%m-%d", errors="coerce"
)

def section(name):
    print("\n" + "=" * 65)
    print(name)
    print("=" * 65)

def check(name, condition):
    count = int(condition.sum())
    print(f"{'PASS' if count == 0 else 'REVIEW'} | {name}: {count}")

# 1. Basic data quality
section("1. BASIC DATA QUALITY")

for name, df in {
    "users": users,
    "subscriptions": subs,
    "events": events,
    "payments": payments,
    "experiments": experiments
}.items():
    print(f"{name}: {len(df):,} rows | {len(df.columns)} columns")
    print(f"  Exact duplicate rows: {df.duplicated().sum()}")
    print(f"  Missing cells: {df.isna().sum().sum()}")

# 2. Identifier and relationship checks
section("2. IDENTIFIER AND RELATIONSHIP CHECKS")

check("Duplicate user IDs", users["user_id"].duplicated())
check("Duplicate subscription user IDs", subs["user_id"].duplicated())
check("Duplicate payment IDs", payments["payment_id"].duplicated())
check("Duplicate experiment user IDs", experiments["user_id"].duplicated())

user_ids = set(users["user_id"])
sub_ids = set(subs["user_id"])
paid_ids = set(subs.loc[subs["paid_start_date"].notna(), "user_id"])
payment_ids = set(payments["user_id"])

for name, df in {
    "subscriptions": subs,
    "events": events,
    "payments": payments,
    "experiments": experiments
}.items():
    check(
        f"{name} orphan user IDs",
        ~df["user_id"].isin(user_ids)
    )

print("Users without subscriptions:", len(user_ids - sub_ids))
print("Users with paid subscriptions:", len(paid_ids))
print("Users with payment records:", len(payment_ids))
print("Paid subscribers without payments:", len(paid_ids - payment_ids))
print("Payment users without paid subscription:", len(payment_ids - paid_ids))

# 3. Subscription plan and status checks
section("3. SUBSCRIPTION VALIDATION")

print("\nPlan counts:")
print(subs["plan"].value_counts(dropna=False).to_string())

print("\nPlan and monthly price:")
print(
    subs.groupby(["plan", "monthly_price"], dropna=False)
    .size().to_string()
)

print("\nStatus counts:")
print(subs["status"].value_counts(dropna=False).to_string())

expected_prices = {"Standard": 12, "Pro": 24}

check(
    "Unknown subscription plans",
    ~subs["plan"].isin(expected_prices)
)

check(
    "Plan and monthly price mismatch",
    subs.apply(
        lambda r: r["monthly_price"] != expected_prices.get(r["plan"]),
        axis=1
    )
)

check("Paid start missing for active/churned",
      subs["status"].isin(["active", "churned"])
      & subs["paid_start_date"].isna())

check("Paid start present for trial expired",
      (subs["status"] == "trial_expired")
      & subs["paid_start_date"].notna())

check("End date missing for churned",
      (subs["status"] == "churned") & subs["end_date"].isna())

check("End date present for active",
      (subs["status"] == "active") & subs["end_date"].notna())

# 4. Payment and revenue validation
section("4. PAYMENT AND REVENUE VALIDATION")

print("Payment amount distribution:")
print(payments["amount"].value_counts(dropna=False).sort_index().to_string())

check("Missing payment dates", payments["payment_date"].isna())
check("Missing payment amounts", payments["amount"].isna())
check("Zero or negative payment amounts", payments["amount"] <= 0)

payment_detail = payments.merge(
    subs[["user_id", "plan", "monthly_price",
          "paid_start_date", "end_date", "status"]],
    on="user_id",
    how="left",
    validate="many_to_one"
)

check(
    "Payment amount differs from subscription price",
    payment_detail["amount"] != payment_detail["monthly_price"]
)

check(
    "Payments before paid start",
    payment_detail["payment_date"] < payment_detail["paid_start_date"]
)

check(
    "Payments after subscription end",
    payment_detail["payment_date"] > payment_detail["end_date"]
)

print("\nRevenue by plan:")
print(
    payment_detail.groupby("plan")["amount"]
    .agg(["count", "sum", "mean"]).round(2).to_string()
)

print("\nOverall payment revenue: $",
      round(payments["amount"].sum(), 2))

print("\nPayments per user:")
print(
    payments.groupby("user_id").size()
    .describe().round(2).to_string()
)

# 5. User and event validation
section("5. USER AND EVENT VALIDATION")

print("\nAcquisition channels:")
print(users["acquisition_channel"].value_counts(dropna=False).to_string())

print("\nDevices:")
print(users["device"].value_counts(dropna=False).to_string())

print("\nCountries:")
print(users["country"].value_counts(dropna=False).head(15).to_string())

check("Negative pre-engagement counts",
      users["pre_engagement_7d"] < 0)

check("Missing event dates", events["event_date"].isna())
check("Missing event types", events["event_type"].isna())

event_users = events.merge(
    users[["user_id", "signup_date"]],
    on="user_id",
    how="left",
    validate="many_to_one"
)

check(
    "Events before user signup",
    event_users["event_date"] < event_users["signup_date"]
)

print("\nEvent type distribution:")
print(events["event_type"].value_counts(dropna=False).to_string())

print("\nExact duplicate event rows:", events.duplicated().sum())
print("Repeated user-date-event combinations:",
      events.duplicated(["user_id", "event_date", "event_type"]).sum())

# 6. Experiment assignment validation
section("6. EXPERIMENT VALIDATION")

print("\nExperiment names:")
print(experiments["experiment"].value_counts(dropna=False).to_string())

print("\nVariant distribution by experiment:")
print(
    experiments.groupby(["experiment", "variant"])
    .size().to_string()
)

check("Missing experiment names", experiments["experiment"].isna())
check("Missing variants", experiments["variant"].isna())
check("Missing assignment dates", experiments["assignment_date"].isna())

# 7. Date boundaries
section("7. DATE RANGE SUMMARY")

for name, df, col in [
    ("Signup", users, "signup_date"),
    ("Trial start", subs, "trial_start_date"),
    ("Paid start", subs, "paid_start_date"),
    ("Subscription end", subs, "end_date"),
    ("Payments", payments, "payment_date"),
    ("Events", events, "event_date"),
    ("Experiment assignment", experiments, "assignment_date")
]:
    print(f"{name}: {df[col].min()} to {df[col].max()}")

section("AUDIT COMPLETE")
print("No source files were modified.")

print("================================================================================")
print("================================================================================")
print("================================================================================")
print("================================================================================")
print("================================================================================")

# 8. Payment frequency and billing pattern
section("8. PAYMENT FREQUENCY VALIDATION")

billing = payments.merge(
    subs[["user_id", "paid_start_date", "end_date",
          "monthly_price", "status"]],
    on="user_id",
    how="left",
    validate="many_to_one"
)

billing = billing.sort_values(["user_id", "payment_date"])

billing["days_from_start"] = (
    billing["payment_date"] - billing["paid_start_date"]
).dt.days

billing["days_between_payments"] = (
    billing.groupby("user_id")["payment_date"]
    .diff().dt.days
)

print("\nDays from paid start to first payment:")
first_payments = billing.groupby("user_id").first()
print(first_payments["days_from_start"].describe().round(2))

print("\nDays between consecutive payments:")
print(billing["days_between_payments"].describe().round(2))

print("\nPayment interval distribution:")
print(
    billing["days_between_payments"]
    .value_counts()
    .sort_index()
    .head(30)
    .to_string()
)

print("\nPayments per user:")
print(
    billing.groupby("user_id").size()
    .value_counts()
    .sort_index()
    .to_string()
)

print("\nPayment count by subscription status:")
print(
    billing.groupby("status")["payment_id"]
    .count()
    .to_string()
)

print("\nPayment count by plan:")
print(
    billing.groupby("monthly_price")["payment_id"]
    .count()
    .to_string()
)


import pandas as pd
from pathlib import Path

# Original dataset location
DATA_DIR = Path("Data")

FILES = [
    "users.csv",
    "subscriptions.csv",
    "events.csv",
    "payments.csv",
    "experiment_assignment.csv"
]

data = {}

print("=" * 65)
print("SUBSCRIPTION PRODUCT ANALYTICS - ORIGINAL DATA AUDIT")
print("=" * 65)

# 1. Load all five datasets
for filename in FILES:
    path = DATA_DIR / filename

    if not path.exists():
        print(f"\nFAIL: Missing file - {filename}")
        continue

    df = pd.read_csv(path)
    data[filename.replace(".csv", "")] = df

    print(f"\n{'-' * 55}")
    print(f"FILE: {filename}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print("Column names:", list(df.columns))

    # Duplicate rows
    print("Duplicate complete rows:", df.duplicated().sum())

    # Missing values
    missing = df.isnull().sum()
    missing = missing[missing > 0]

    if missing.empty:
        print("Missing values: None")
    else:
        print("Missing values:")
        print(missing.to_string())

    # Numeric column summaries
    numeric = df.select_dtypes(include="number")

    if not numeric.empty:
        print("\nNumeric ranges:")
        print(numeric.agg(["min", "max"]).to_string())

    # Date column ranges
    date_columns = [
        col for col in df.columns
        if "date" in col.lower() or col.lower().endswith("_at")
    ]

    for col in date_columns:
        dates = pd.to_datetime(df[col], errors="coerce")
        valid = dates.dropna()

        if not valid.empty:
            print(
                f"{col}: {valid.min().date()} to "
                f"{valid.max().date()}"
            )

# 2. Primary key checks
print("\n" + "=" * 65)
print("IDENTIFIER CHECKS")
print("=" * 65)

key_columns = {
    "users": "user_id",
    "subscriptions": "user_id",
    "payments": "payment_id",
    "experiment_assignment": "user_id"
}

for table, key in key_columns.items():
    if table not in data or key not in data[table].columns:
        print(f"REVIEW: {table}.{key} not found")
        continue

    df = data[table]
    duplicates = df[key].duplicated().sum()
    nulls = df[key].isnull().sum()

    print(
        f"{table}.{key} | "
        f"Duplicate IDs: {duplicates} | "
        f"Null IDs: {nulls}"
    )

# 3. User ID relationship checks
print("\n" + "=" * 65)
print("USER ID RELATIONSHIP CHECKS")
print("=" * 65)

if "users" in data and "user_id" in data["users"].columns:
    user_ids = set(data["users"]["user_id"].dropna())

    for table in ["subscriptions", "events", "payments",
                  "experiment_assignment"]:

        if table not in data or "user_id" not in data[table].columns:
            print(f"REVIEW: {table} has no user_id column")
            continue

        linked_ids = set(data[table]["user_id"].dropna())
        orphan_ids = linked_ids - user_ids

        print(
            f"{table}: "
            f"Orphan user IDs = {len(orphan_ids)}"
        )

print("\n" + "=" * 65)
print("AUDIT FINISHED - REVIEW ALL OUTPUTS")
print("=" * 65)

import pandas as pd

events = pd.read_csv("Data/events.csv")
subscriptions = pd.read_csv("Data/subscriptions.csv")

print("\n========== EVENT DUPLICATE INVESTIGATION ==========")

print("Event types:")
print(events["event_type"].value_counts(dropna=False))

print("\nExact duplicate event rows:")
print(events.duplicated().sum())

print("\nRepeated user-date-event combinations:")
print(
    events.groupby(["user_id", "event_date", "event_type"])
    .size()
    .value_counts()
    .sort_index()
    .to_string()
)

print("\nSample duplicate event records:")
print(
    events[events.duplicated(keep=False)]
    .sort_values(["user_id", "event_date", "event_type"])
    .head(15)
    .to_string(index=False)
)

print("\n========== SUBSCRIPTION STATUS INVESTIGATION ==========")

print(pd.crosstab(
    subscriptions["status"],
    subscriptions["paid_start_date"].isna(),
    margins=True
))

print("\nEnd date missing by status:")
print(pd.crosstab(
    subscriptions["status"],
    subscriptions["end_date"].isna(),
    margins=True
))

print("\n========== RAW DATE FORMAT INVESTIGATION ==========")

for filename, column in [
    ("users.csv", "signup_date"),
    ("subscriptions.csv", "trial_start_date"),
    ("payments.csv", "payment_date"),
    ("events.csv", "event_date"),
    ("experiment_assignment.csv", "assignment_date")
]:
    df = pd.read_csv(f"Data/{filename}")
    print(f"\n{filename} - {column}")
    print(df[column].dropna().astype(str).head(10).to_list())

import pandas as pd

users = pd.read_csv("Data/users.csv")
subs = pd.read_csv("Data/subscriptions.csv")

# Parse dates using the observed source formats
users["signup_date"] = pd.to_datetime(
    users["signup_date"], format="%m/%d/%y", errors="coerce"
)

for col in ["trial_start_date", "paid_start_date", "end_date"]:
    subs[col] = pd.to_datetime(
        subs[col], format="%m/%d/%y", errors="coerce"
    )

# Join signup date to subscription records
df = subs.merge(
    users[["user_id", "signup_date"]],
    on="user_id",
    how="left",
    validate="one_to_one"
)

print("\n========== DATE CONSISTENCY AUDIT ==========")

checks = {
    "Invalid signup dates": df["signup_date"].isna(),
    "Invalid trial dates": df["trial_start_date"].isna(),
    "Trial starts before signup": (
        df["trial_start_date"] < df["signup_date"]
    ),
    "Paid start before trial": (
        df["paid_start_date"] < df["trial_start_date"]
    ),
    "End date before paid start": (
        df["end_date"] < df["paid_start_date"]
    ),
    "End date missing for churned users": (
        (df["status"] == "churned") & df["end_date"].isna()
    ),
    "Paid date present for trial expired": (
        (df["status"] == "trial_expired")
        & df["paid_start_date"].notna()
    )
}

for name, condition in checks.items():
    print(f"{name}: {condition.sum()}")

print("\nSubscription date ranges:")
for col in ["trial_start_date", "paid_start_date", "end_date"]:
    print(col, df[col].min(), "to", df[col].max())


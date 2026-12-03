import pandas as pd


def clean_hospitals(df):
    """Keep useful columns, rename them for BigQuery, and fix data types."""
    keep = {
        "Facility ID": "facility_id",
        "Facility Name": "facility_name",
        "City/Town": "city",
        "State": "state",
        "ZIP Code": "zip_code",
        "Hospital Type": "hospital_type",
        "Hospital Ownership": "hospital_ownership",
        "Emergency Services": "emergency_services",
        "Hospital overall rating": "overall_rating",
    }
    df = df[list(keep.keys())].rename(columns=keep)

    # "Not Available" becomes empty, then convert to a whole number (1 to 5)
    df["overall_rating"] = pd.to_numeric(df["overall_rating"], errors="coerce").astype("Int64")

    # "Yes"/"No" becomes True/False
    df["emergency_services"] = df["emergency_services"].str.strip().str.lower() == "yes"

    # Remove exact duplicate hospitals
    df = df.drop_duplicates(subset="facility_id")
    return df


def clean_care(df):
    """Keep useful columns, rename them, and convert scores and dates."""
    keep = {
        "Facility ID": "facility_id",
        "Condition": "condition",
        "Measure ID": "measure_id",
        "Measure Name": "measure_name",
        "Score": "score_raw",
        "Sample": "sample_size",
        "Start Date": "start_date",
        "End Date": "end_date",
    }
    df = df[list(keep.keys())].rename(columns=keep)

    # Numeric score when possible; text like "Not Available" becomes empty
    df["score"] = pd.to_numeric(df["score_raw"], errors="coerce")
    df["sample_size"] = pd.to_numeric(df["sample_size"], errors="coerce").astype("Int64")

    # Convert text dates like 01/01/2025 into real dates
    df["start_date"] = pd.to_datetime(df["start_date"], format="%m/%d/%Y", errors="coerce").dt.date
    df["end_date"] = pd.to_datetime(df["end_date"], format="%m/%d/%Y", errors="coerce").dt.date

    df = df.drop_duplicates()
    return df


def quality_report(name, df):
    """Print a simple data-quality summary."""
    print(f"\n--- {name} ---")
    print("Rows:", len(df))
    print("Duplicate rows:", df.duplicated().sum())
    print("Empty values per column:")
    print(df.isna().sum())


if __name__ == "__main__":
    hospitals = pd.read_csv("data/hospital_general_information.csv", dtype=str)
    care = pd.read_csv("data/timely_effective_care.csv", dtype=str)

    hospitals_clean = clean_hospitals(hospitals)
    care_clean = clean_care(care)

    quality_report("Hospitals (clean)", hospitals_clean)
    quality_report("Timely care (clean)", care_clean)

    print("\nHospitals sample:")
    print(hospitals_clean.head(3))
    print("\nTimely care sample:")
    print(care_clean.head(3))
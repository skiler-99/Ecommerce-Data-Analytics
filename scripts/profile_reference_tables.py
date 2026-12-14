
from pathlib import Path
import pandas as pd

# Configure project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed"

METADATA_PATH = (
    PROJECT_ROOT / "reports" / "processed_schema_metadata.csv"
)

# Load existing schema metadata
metadata = pd.read_csv(METADATA_PATH)

# Configure reference tables
reference_tables = {
    "Category Translation": "category_translation_cleaned.csv",
    "Geolocation ZIP Lookup": "geolocation_zip_lookup.csv"
}

integer_dtypes = {"int64", "Int64"}
numeric_dtypes = {"int64", "Int64", "float64", "Float64"}

print("=" * 75)
print("REFERENCE TABLE DATABASE COMPATIBILITY PROFILING")
print("=" * 75)

for dataset_name, filename in reference_tables.items():

    # Read CSV values without automatic numeric inference
    dataframe = pd.read_csv(
        PROCESSED_DATA_PATH / filename,
        dtype="string",
        keep_default_na=False,
        na_values=[""]
    )

    # Retrieve expected column metadata
    table_metadata = metadata.loc[
        metadata["Dataset"].eq(dataset_name)
    ].sort_values("Column_Position")

    # Verify column structure
    assert dataframe.columns.tolist() == (
        table_metadata["Column_Name"].tolist()
    ), f"Column mismatch: {dataset_name}"

    profile_records = []

    for row in table_metadata.itertuples(index=False):

        column = row.Column_Name
        dtype = row.Pandas_Data_Type
        values = dataframe[column].dropna()

        result = {
            "Column": column,
            "Missing": dataframe[column].isna().sum(),
            "Max_Length": None,
            "Minimum": None,
            "Maximum": None,
            "Whole_Numbers": None
        }

        # Verify missing-value counts
        assert result["Missing"] == row.Missing_Values, (
            f"Missing-value mismatch: {dataset_name}.{column}"
        )

        # Profile numerical attributes
        if dtype in numeric_dtypes:

            numbers = pd.to_numeric(values, errors="raise")

            result["Minimum"] = numbers.min()
            result["Maximum"] = numbers.max()

            result["Whole_Numbers"] = bool(
                numbers.mod(1).eq(0).all()
            )

            if dtype in integer_dtypes:
                assert result["Whole_Numbers"]

        # Validate Boolean representations
        elif dtype in {"bool", "boolean"}:

            assert values.isin(["True", "False"]).all(), (
                f"Invalid Boolean values: {column}"
            )

        # Profile textual attributes
        else:

            result["Max_Length"] = values.str.len().max()

        profile_records.append(result)

    profile_summary = pd.DataFrame(profile_records)

    print(f"\nDATASET: {dataset_name}")
    print("-" * 75)
    print("Shape:", dataframe.shape)

    print(profile_summary.to_string(index=False))

    # Additional table-specific validation
    if dataset_name == "Category Translation":

        print("\nTranslation source distribution:")
        print(dataframe["translation_source"].value_counts())

        print("Portuguese categories unique:",
              dataframe["product_category_name"].is_unique)

        print("English categories unique:",
              dataframe["product_category_name_english"].is_unique)

    elif dataset_name == "Geolocation ZIP Lookup":

        zip_values = dataframe[
            "geolocation_zip_prefix_standardized"
        ]

        print("\nZIP prefixes unique:", zip_values.is_unique)

        print("All ZIP prefixes contain five digits:",
              zip_values.str.fullmatch(
                  r"[0-9]{5}"
              ).fillna(False).all())

print("\n" + "=" * 75)
print("Reference table profiling completed.")

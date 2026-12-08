import pandas as pd
import numpy as np
import pandas as pd


def normalize_city_name(series: pd.Series) -> pd.Series:
    """
    Normalize city names for geographical comparison.

    Convert text to lowercase, remove accents,
    trim surrounding whitespace and collapse
    consecutive whitespace characters.

    Preserve missing values.
    """

    return (
        series.astype("string")
        .str.lower()
        .str.strip()
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("utf-8")
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
    
def standardize_zip_prefix(series: pd.Series) -> pd.Series:
    """
    Standardize postal code prefixes into
    five-character strings with leading zeros.

    Preserve missing values.
    """

    return (
        series.astype("string")
        .str.zfill(5)
    )

def haversine_distance(lat1, lng1, lat2, lng2):
    """
    Calculate approximate great-circle distance
    between geographical coordinates in kilometres.

    Support scalar values, NumPy arrays and Pandas Series.
    """

    earth_radius = 6371.0

    # Convert degrees into radians
    lat1 = np.radians(lat1)
    lng1 = np.radians(lng1)
    lat2 = np.radians(lat2)
    lng2 = np.radians(lng2)

    # Calculate coordinate differences
    delta_lat = lat2 - lat1
    delta_lng = lng2 - lng1

    # Apply the Haversine formula
    a = (
        np.sin(delta_lat / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin(delta_lng / 2) ** 2
    )

    # Protect against floating-point rounding errors
    a = np.clip(a, 0, 1)

    c = 2 * np.arcsin(np.sqrt(a))

    return earth_radius * c

def enrich_geographical_data(
    dataframe: pd.DataFrame,
    geo_reference: pd.DataFrame,
    entity: str
) -> pd.DataFrame:
    """
    Enrich customer or seller records using a ZIP-level
    geographical reference.

    Preserve original records and attributes while adding
    geographical quality and analytical eligibility flags.
    """

    # Validate supported entity types
    if entity not in {"customer", "seller"}:
        raise ValueError(
            "Entity must be 'customer' or 'seller'."
        )

    # Define entity-specific column names
    zip_column = f"{entity}_zip_prefix_standardized"
    state_column = f"{entity}_state"
    city_column = f"{entity}_city_normalized"

    # Valid Brazilian state codes
    valid_states = {
        "AC", "AL", "AP", "AM", "BA", "CE", "DF",
        "ES", "GO", "MA", "MT", "MS", "MG", "PA",
        "PB", "PR", "PE", "PI", "RJ", "RN", "RS",
        "RO", "RR", "SC", "SP", "SE", "TO"
    }

    # Perform geographical enrichment join
    enriched = dataframe.merge(
        geo_reference,
        left_on=zip_column,
        right_on="geolocation_zip_prefix_standardized",
        how="left",
        validate="many_to_one",
        indicator="geo_merge_status"
    )

    # Define common geographical conditions
    matched = enriched["geo_merge_status"].eq("both")

    state_available = enriched["reference_state"].notna()
    city_available = enriched["reference_city"].notna()

    state_agreement = (
        enriched[state_column]
        .eq(enriched["reference_state"])
        .fillna(False)
    )

    city_agreement = (
        enriched[city_column]
        .eq(enriched["reference_city"])
        .fillna(False)
    )

    coordinates_available = (
        enriched[
            ["reference_latitude", "reference_longitude"]
        ].notna().all(axis=1)
    )

    distance_reliable = (
        enriched["is_valid_distance_analysis"]
        .astype("boolean")
        .fillna(False)
    )

    # Create geographical coverage flags
    enriched["flag_unmatched_zip"] = ~matched

    enriched["flag_missing_reference_state"] = (
        matched & ~state_available
    )

    enriched["flag_missing_reference_city"] = (
        matched & ~city_available
    )

    # Create location consistency flags
    enriched[f"flag_{entity}_state_mismatch"] = (
        matched
        & state_available
        & ~state_agreement
    )

    enriched[f"flag_{entity}_city_mismatch"] = (
        matched
        & state_available
        & city_available
        & state_agreement
        & ~city_agreement
    )

    # Create coordinate quality flags
    enriched["flag_missing_reference_coordinates"] = (
        matched & ~coordinates_available
    )

    enriched["flag_unreliable_reference_coordinates"] = (
        matched
        & coordinates_available
        & ~distance_reliable
    )

    # Define entity-specific quality flag columns
    quality_columns = [
        "flag_unmatched_zip",
        "flag_missing_reference_state",
        "flag_missing_reference_city",
        f"flag_{entity}_state_mismatch",
        f"flag_{entity}_city_mismatch",
        "flag_missing_reference_coordinates",
        "flag_unreliable_reference_coordinates"
    ]

    # Create combined geographical quality flag
    enriched[f"has_{entity}_geographical_issue"] = (
        enriched[quality_columns].any(axis=1)

        | enriched["has_geographical_quality_issue"]
        .astype("boolean")
        .fillna(False)
    )

    # State-level analytical eligibility
    enriched[f"is_valid_{entity}_state_analysis"] = (
        enriched[state_column].isin(valid_states)
    )

    # Reference-consistent city eligibility
    enriched[f"is_valid_{entity}_city_analysis"] = (
        enriched[f"is_valid_{entity}_state_analysis"]
        & matched
        & state_available
        & city_available
        & state_agreement
        & city_agreement
    )

    # Approximate map eligibility
    enriched[f"is_valid_{entity}_map_analysis"] = (
        enriched[f"is_valid_{entity}_city_analysis"]
        & coordinates_available

        & ~enriched["flag_zip_state_conflict"]
        .astype("boolean")
        .fillna(True)
    )

    # Conservative geographical distance eligibility
    enriched[f"is_valid_{entity}_distance_analysis"] = (
        enriched[f"is_valid_{entity}_map_analysis"]
        & distance_reliable
    )

    return enriched
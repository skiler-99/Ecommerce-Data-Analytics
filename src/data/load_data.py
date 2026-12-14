from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]

#Raw Data Folder
DATA_PATH = PROJECT_ROOT / "data" / "raw"

def load_csv(filename: str) -> pd.DataFrame:
    """_summary_

    Args:
        filename (str): CSV filename

    Returns:
        pd.DataFrame: pandas.DataFrame
    """
    file_path = DATA_PATH / filename
    
    if not file_path.exists():
        raise FileNotFoundError(f"{filename} not found in {DATA_PATH}")
    
    return pd.read_csv(file_path)

def load_processed_csv(
    file_path,
    reference_dataframe: pd.DataFrame
) -> pd.DataFrame:
    """
    Reload a processed CSV using its reference schema.

    Restore datetime, categorical, numerical, Boolean
    and object-type Boolean columns for round-trip
    integrity verification.
    """

    dtype_config = {}
    datetime_columns = []
    categorical_columns = {}
    object_boolean_columns = []

    # Identify column restoration requirements
    for column, dtype in reference_dataframe.dtypes.items():

        if pd.api.types.is_datetime64_any_dtype(dtype):

            datetime_columns.append(column)

        elif isinstance(dtype, pd.CategoricalDtype):

            categorical_columns[column] = dtype
            dtype_config[column] = "string"

        elif pd.api.types.is_object_dtype(dtype):

            non_missing_values = (
                reference_dataframe[column].dropna()
            )

            # Detect object columns containing Boolean values
            if (
                not non_missing_values.empty
                and non_missing_values.map(
                    lambda value: isinstance(
                        value, (bool, np.bool_)
                    )
                ).all()
            ):

                object_boolean_columns.append(column)

                dtype_config[column] = "boolean"

            else:

                dtype_config[column] = dtype

        else:

            dtype_config[column] = dtype

    # Reload CSV using explicit schema
    dataframe = pd.read_csv(
        file_path,
        encoding="utf-8",
        dtype=dtype_config,
        keep_default_na=False,
        na_values=[""],
        float_precision="round_trip",
        true_values=["True"],
        false_values=["False"]
    )

    # Restore datetime columns
    for column in datetime_columns:

        dataframe[column] = pd.to_datetime(
            dataframe[column],
            format="%Y-%m-%d %H:%M:%S",
            errors="raise"
        ).astype(reference_dataframe[column].dtype)

    # Restore categorical columns
    for column, dtype in categorical_columns.items():

        dataframe[column] = dataframe[column].astype(dtype)

    # Restore object-type Boolean columns
    for column in object_boolean_columns:

        dataframe[column] = (
            dataframe[column]
            .astype(object)
            .where(dataframe[column].notna(), np.nan)
        )

    return dataframe
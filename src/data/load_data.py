from pathlib import Path
import pandas as pd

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
    
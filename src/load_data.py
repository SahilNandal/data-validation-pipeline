import pandas as pd


def load_csv(path):
    """
    Load raw CSV data into a pandas DataFrame.

    dtype=str preserves messy values exactly as they appear in the raw file.
    keep_default_na=False keeps blanks as empty strings so validators can catch them.
    """
    try:
        return pd.read_csv(path, dtype=str, keep_default_na=False)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Input file not found: {path}") from exc
    except Exception as exc:
        raise RuntimeError(f"Failed to load CSV file: {path}") from exc

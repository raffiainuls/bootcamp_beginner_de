import pandas as pd


def extract(path):
    """E: read the raw sales file into a table."""
    return pd.read_csv(path)

"""Execute cleaning, segmentation, EDA, statistical analysis and report generation."""
from src.data_cleaning import run as clean
from src.feature_engineering import run as features
from src.analysis import run as analyze
from src.sql_snapshot import run as sql_snapshot

def main():
    base, _ = clean()
    df, _ = features(base)
    # Re-read the actual exported data, so business and SQL results reconcile.
    analyze()
    sql_snapshot()

if __name__ == "__main__":
    main()

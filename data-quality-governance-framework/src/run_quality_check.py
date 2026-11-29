import pandas as pd
from config.rules_config import QualityConfig
from src.generate_batch_data import create_sample_ledger_batch
from src.quality_engine import evaluate_rows
from src.quarantine_store import persist_results


def main(config: QualityConfig = QualityConfig()) -> None:
    if not config.raw_batch_path.exists():
        create_sample_ledger_batch(config.raw_batch_path)

    raw_df = pd.read_csv(config.raw_batch_path, dtype=str, keep_default_na=False)
    valid_df, quarantine_df, metrics = evaluate_rows(raw_df, config)
    persist_results(
        valid_df=valid_df,
        quarantine_df=quarantine_df,
        metrics=metrics,
        clean_path=config.clean_output_path,
        quarantine_path=config.quarantine_output_path,
        metrics_path=config.metrics_output_path,
    )
    print(
        f"Quality check complete: {metrics['valid_rows']} clean rows, "
        f"{metrics['quarantined_rows']} quarantined rows, "
        f"null_reduction={metrics['null_reduction_ratio']*100:.1f}%."
    )


if __name__ == "__main__":
    main()
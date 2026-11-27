"""
FloodGuard AI - Standalone Model Training & Benchmark Script
Run this script to train models on the India Flood Risk Prediction dataset,
evaluate performance, verify mathematical metric consistency, and output saved model artifacts.

Usage:
    python train_model.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Ensure UTF-8 console encoding on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from src.data_loader import load_raw_dataset, validate_dataset
from src.model_trainer import train_and_evaluate_models
from src.config import MODEL_PATH, METRICS_PATH


def main():
    print("=" * 105)
    print(" FloodGuard AI — Machine Learning Model Training, Benchmark & Audit Engine")
    print("=" * 105)

    print("\n[1/4] Ingesting and validating India Flood Risk Prediction dataset...")
    df = load_raw_dataset()
    val_report = validate_dataset(df)

    if not val_report["is_valid"]:
        print(f"ERROR: Dataset validation failed with errors: {val_report['errors']}")
        sys.exit(1)

    print(f"  -> Successfully verified {val_report['rows']} rows and {val_report['columns']} columns.")
    print(f"  -> Target class distribution: {val_report['target_distribution']['proportions']}")

    print("\n[2/4] Training and cross-validating candidate ML pipelines...")
    pipelines, metadata = train_and_evaluate_models(df=df, save_artifacts=True)

    print("\n[3/4] Model Benchmark Results (Holdout Test Set & 5-Fold Stratified CV):")
    print("-" * 105)
    header = f"{'Model':<30} | {'Acc':<7} | {'Prec':<7} | {'Rec':<7} | {'F1':<7} | {'Macro F1':<8} | {'ROC-AUC':<7} | {'CV Acc (5F)':<14} | {'Checks':<7}"
    print(header)
    print("-" * 105)

    benchmarks = metadata["models_benchmarks"]
    for model_name, metrics in benchmarks.items():
        row = (
            f"{model_name:<30} | "
            f"{metrics['accuracy']:<7.4f} | "
            f"{metrics['precision']:<7.4f} | "
            f"{metrics['recall']:<7.4f} | "
            f"{metrics['f1_score']:<7.4f} | "
            f"{metrics['macro_f1']:<8.4f} | "
            f"{metrics['roc_auc']:<7.4f} | "
            f"{metrics['cv_accuracy_mean']:.4f} ± {metrics['cv_accuracy_std']:.4f} | "
            f"{metrics['consistency_check']:<7}"
        )
        print(row)
    print("-" * 105)

    print("\nPer-Class Performance (Primary: Random Forest):")
    rf_bench = benchmarks["Random Forest (Primary)"]
    print(f"  Class 0 (No Flood)       -> Precision: {rf_bench['class_0_metrics']['precision']:.4f}, Recall: {rf_bench['class_0_metrics']['recall']:.4f}, F1: {rf_bench['class_0_metrics']['f1_score']:.4f} (Support: {rf_bench['class_0_metrics']['support']})")
    print(f"  Class 1 (Flood Occurred) -> Precision: {rf_bench['class_1_metrics']['precision']:.4f}, Recall: {rf_bench['class_1_metrics']['recall']:.4f}, F1: {rf_bench['class_1_metrics']['f1_score']:.4f} (Support: {rf_bench['class_1_metrics']['support']})")

    print("\nWhy Recall is Critical in Flood Disaster Warning:")
    print("  " + metadata["recall_importance_justification"])

    print("\n[4/4] Top Contributing Features (Gini Importances):")
    for feat, imp in list(metadata["feature_importance"].items())[:7]:
        print(f"  - {feat:<25}: {imp:.4f} ({imp*100:.1f}%)")

    print(f"\nModel pipeline saved to: {MODEL_PATH}")
    print(f"Evaluation metrics saved to: {METRICS_PATH}")
    print("\nScientific Audit Findings:")
    print(f"  {metadata['scientific_audit_findings']['root_cause_of_low_accuracy']}")
    print("\n[SUCCESS] FloodGuard AI model training successfully completed.")


if __name__ == "__main__":
    main()

"""
FloodGuard AI - Shared Application State & Resource Caching
Provides process-level cached access to datasets and ML pipelines across all multi-page modules.
"""

import streamlit as st
from src.data_loader import (
    load_raw_dataset,
    validate_dataset,
    enrich_dataset,
    get_dataset_statistics,
)
from src.model_trainer import load_or_train_pipeline


@st.cache_data(show_spinner=False)
def get_cached_dataset():
    """
    Cached loader for the India Flood Risk dataset.
    Returns:
        raw_df: Original DataFrame
        enriched_df: Enriched DataFrame with calculated risk indices
        validation: Dataset validation dictionary
        stats: Statistical summary dictionary
    """
    raw_df = load_raw_dataset()
    enriched_df = enrich_dataset(raw_df)
    validation = validate_dataset(raw_df)
    stats = get_dataset_statistics(enriched_df)
    return raw_df, enriched_df, validation, stats


@st.cache_resource(show_spinner=False)
def get_cached_model():
    """
    Cached loader for the trained ML pipeline and evaluation metadata.
    Returns:
        pipeline: Trained scikit-learn Pipeline (preprocessing + classifier)
        metadata: Model metrics, feature importances, and validation report
    """
    pipeline, metadata = load_or_train_pipeline()
    return pipeline, metadata

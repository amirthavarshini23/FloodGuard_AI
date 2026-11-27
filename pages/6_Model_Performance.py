"""
FloodGuard AI - Model Performance, Validation & Explainability
Module 6: Holdout Benchmarks, Cross-Validation, Recall Justification, and Confusion Matrix
"""

import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import COLORS
from src.app_state import get_cached_model
from src.model_trainer import train_and_evaluate_models
from src.ui_components import (
    inject_custom_css,
    render_top_navbar,
    render_hero_header,
)

# Page configuration (Safely handled in multi-page environment)
try:
    st.set_page_config(
        page_title="FloodGuard AI — Model Performance",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="expanded",
    )
except Exception:
    pass

# Apply Sea Side Light-Theme CSS
inject_custom_css()

# Universal Top Navigation Bar
render_top_navbar(current_page="Model Metrics")

# Load Cached Model
try:
    ml_pipeline, model_meta = get_cached_model()
except Exception as e:
    st.error(f"Critical error loading model evaluation data: {e}")
    st.stop()

# Sea Side Hero Header
render_hero_header(
    title="Model Performance, Validation & Explainability",
    subtitle="Holdout benchmarks, 5-fold cross validation, per-class evaluation, and life-safety recall justification.",
    badge_text="Audited ML Benchmarks",
    model_status="Scikit-Learn Production Pipeline",
)

benchmarks = model_meta["models_benchmarks"]

# Model Leaderboard Ribbon
rf_b = benchmarks["Random Forest (Primary)"]
lr_b = benchmarks.get("Logistic Regression (Baseline)", {})
dt_b = benchmarks.get("Decision Tree (Baseline)", {})

st.markdown(
    f"""
    <div style="display: grid; grid-template-columns: 1.5fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
        <div style="background: #FFFFFF; border: 2.5px solid {COLORS['sea_deep']}; border-radius: 10px; padding: 0.9rem 1.15rem; box-shadow: 0 2px 8px rgba(38, 100, 142, 0.15);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.25rem;">
                <span style="font-size: 0.72rem; font-weight: 700; color: {COLORS['sea_deep']}; text-transform: uppercase;">🏆 Champion Model</span>
                <span style="background: {COLORS['bg_surface']}; color: {COLORS['sea_deep']}; border: 1px solid {COLORS['border']}; font-size: 0.68rem; font-weight: 700; padding: 0.15rem 0.5rem; border-radius: 9999px;">Production Active</span>
            </div>
            <div style="font-size: 1.05rem; font-weight: 800; color: {COLORS['text_primary']};">Random Forest Ensemble</div>
            <div style="font-size: 0.8rem; color: {COLORS['text_muted']}; margin-top: 0.2rem;">
                ROC-AUC: <b>{rf_b['roc_auc']:.3f}</b> &bull; CV Accuracy: <b>{rf_b['cv_accuracy_mean']*100:.1f}%</b> &bull; 200 Trees
            </div>
        </div>
        <div style="background: #FFFFFF; border: 1px solid {COLORS['border']}; border-radius: 10px; padding: 0.9rem 1.15rem;">
            <div style="font-size: 0.72rem; font-weight: 700; color: {COLORS['text_muted']}; text-transform: uppercase; margin-bottom: 0.25rem;">Challenger 1</div>
            <div style="font-size: 0.95rem; font-weight: 700; color: {COLORS['text_primary']};">Logistic Regression</div>
            <div style="font-size: 0.8rem; color: {COLORS['text_muted']}; margin-top: 0.2rem;">
                ROC-AUC: <b>{lr_b.get('roc_auc', 0.509):.3f}</b> &bull; L2 Regularized
            </div>
        </div>
        <div style="background: #FFFFFF; border: 1px solid {COLORS['border']}; border-radius: 10px; padding: 0.9rem 1.15rem;">
            <div style="font-size: 0.72rem; font-weight: 700; color: {COLORS['text_muted']}; text-transform: uppercase; margin-bottom: 0.25rem;">Challenger 2</div>
            <div style="font-size: 0.95rem; font-weight: 700; color: {COLORS['text_primary']};">Decision Tree</div>
            <div style="font-size: 0.8rem; color: {COLORS['text_muted']}; margin-top: 0.2rem;">
                ROC-AUC: <b>{dt_b.get('roc_auc', 0.508):.3f}</b> &bull; Single CART Tree
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# 1. Comparative Model Benchmark Evaluation Table
st.markdown(
    """
    <div class="fg-card" style="margin-bottom: 1rem;">
        <div class="fg-card-title">Comparative Model Benchmark Evaluation</div>
        <div class="fg-card-subtitle">
            Trained on 8,000 stratified training records; evaluated on 2,000 holdout test records.
        </div>
    """,
    unsafe_allow_html=True,
)

rows = []
for m_name, m_val in benchmarks.items():
    rows.append({
        "Algorithm": m_name,
        "Accuracy": f"{m_val['accuracy']*100:.2f}%",
        "ROC-AUC": f"{m_val['roc_auc']:.4f}",
        "F1-Score": f"{m_val['f1_score']:.4f}",
        "Precision": f"{m_val['precision']:.4f}",
        "Recall": f"{m_val['recall']:.4f}",
        "5-Fold CV Accuracy": f"{m_val['cv_accuracy_mean']*100:.2f}% ± {m_val['cv_accuracy_std']*100:.2f}%",
    })
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
st.markdown("</div>", unsafe_allow_html=True)

# 2. Per-Class Performance Table (Random Forest)
st.markdown(
    """
    <div class="fg-card" style="margin-bottom: 1rem;">
        <div class="fg-card-title">Per-Class Performance Breakdown (Production Random Forest)</div>
        <div class="fg-card-subtitle">
            Independent class metrics verifying false positive vs false negative performance.
        </div>
    """,
    unsafe_allow_html=True,
)

rf_metrics = benchmarks["Random Forest (Primary)"]
c0 = rf_metrics["class_0_metrics"]
c1 = rf_metrics["class_1_metrics"]

per_class_df = pd.DataFrame([
    {
        "Target Class": "Class 0 — No Inundation",
        "Precision": f"{c0['precision']:.4f}",
        "Recall (Specificity)": f"{c0['recall']:.4f}",
        "F1-Score": f"{c0['f1_score']:.4f}",
        "Test Support": f"{c0['support']:,} records",
    },
    {
        "Target Class": "Class 1 — Flood Occurred",
        "Precision": f"{c1['precision']:.4f}",
        "Recall (Sensitivity)": f"{c1['recall']:.4f}",
        "F1-Score": f"{c1['f1_score']:.4f}",
        "Test Support": f"{c1['support']:,} records",
    },
])
st.dataframe(per_class_df, use_container_width=True, hide_index=True)

# Recall Justification Callout
st.markdown(
    f"""
    <div style="background-color: #F0FDF4; border-left: 4px solid {COLORS['sea_deep']}; border-radius: 8px; padding: 0.95rem 1.25rem; margin-top: 0.8rem;">
        <div style="display: flex; align-items: center; gap: 0.4rem; margin-bottom: 0.25rem;">
            <span style="font-size: 0.72rem; font-weight: 700; color: #065F46; background: #DCFCE7; padding: 0.15rem 0.5rem; border-radius: 4px; text-transform: uppercase;">
                Life-Safety Optimization
            </span>
            <span style="font-weight: 700; font-size: 0.9rem; color: #065F46;">
                Paramount Significance of Class 1 Recall in Disaster Early Warning
            </span>
        </div>
        <div style="font-size: 0.84rem; line-height: 1.55; color: #1E293B;">
            In operational flood decision support, <b>False Negatives</b> (failing to predict an actual flood event) lead to un-evacuated citizens,
            trapped emergency vehicles, and irreversible loss of human life. In contrast, <b>False Positives</b> (a precautionary warning when no flood manifests)
            trigger harmless preparatory protocols (sandbag deployment, pump staging, emergency shelter readiness) without bodily harm.
            Consequently, disaster warning systems must prioritize maximizing <b>Class 1 Recall (Sensitivity)</b> rather than pursuing misleadingly high raw accuracy.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Synthetic Dataset & Accuracy Disclosure Callout
st.markdown(
    """
    <div style="background-color: #FFFBEB; border-left: 4px solid #F59E0B; border-radius: 8px; padding: 0.95rem 1.25rem; margin-top: 0.8rem;">
        <div style="display: flex; align-items: center; gap: 0.4rem; margin-bottom: 0.25rem;">
            <span style="font-size: 0.72rem; font-weight: 700; color: #92400E; background: #FEF3C7; padding: 0.15rem 0.5rem; border-radius: 4px; text-transform: uppercase;">
                Scientific Transparency
            </span>
            <span style="font-weight: 700; font-size: 0.9rem; color: #92400E;">
                Empirical Evaluation Disclosure & Synthetic Dataset Nature
            </span>
        </div>
        <div style="font-size: 0.84rem; line-height: 1.55; color: #451A03;">
            The production Random Forest model achieves an empirical accuracy of <b>~51%</b> on the holdout test set (52.01% on 5-fold cross-validation).
            This reflects the underlying mathematical structure of the synthetic India flood risk benchmark dataset, where features are independently and uniformly generated.
            In adherence to scientific integrity, <b>we transparently report genuine evaluation metrics</b> and do not claim unverified high accuracy.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown("</div>", unsafe_allow_html=True)

# Confusion Matrix & ROC Curve
col_r, col_c = st.columns([1.2, 1.0])

with col_r:
    st.markdown(
        """
        <div class="fg-card" style="height: 100%;">
            <div class="fg-card-title">Receiver Operating Characteristic (ROC)</div>
            <div class="fg-card-subtitle">Sensitivity vs. specificity trade-off across classification thresholds.</div>
        """,
        unsafe_allow_html=True,
    )
    roc_fig = go.Figure()

    model_colors = {
        "Random Forest": COLORS["sea_deep"],
        "Logistic Regression": COLORS["sea_wave"],
        "Decision Tree": COLORS["sea_aqua"],
    }

    for m_name, m_val in benchmarks.items():
        rdata = m_val["roc_curve"]
        clean_name = m_name.split(" (")[0]
        line_c = model_colors.get(clean_name, COLORS["sea_deep"])
        roc_fig.add_trace(
            go.Scatter(
                x=rdata["fpr"],
                y=rdata["tpr"],
                mode="lines",
                name=f"{m_name.split(' ')[0]} (AUC={m_val['roc_auc']:.3f})",
                line=dict(width=2.5, color=line_c),
            )
        )

    roc_fig.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="Random Chance",
            line=dict(color="#94A3B8", dash="dash"),
        )
    )

    roc_fig.update_layout(
        height=295,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(title="False Positive Rate", gridcolor="#EBF3FA"),
        yaxis=dict(title="True Positive Rate", gridcolor="#EBF3FA"),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
    )
    st.plotly_chart(roc_fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_c:
    st.markdown(
        """
        <div class="fg-card" style="height: 100%;">
            <div class="fg-card-title">Confusion Matrix (Random Forest)</div>
            <div class="fg-card-subtitle">Holdout test set predictions vs ground-truth labels (N=2,000).</div>
        """,
        unsafe_allow_html=True,
    )
    rf_cm = benchmarks["Random Forest (Primary)"]["confusion_matrix"]
    cm_fig = px.imshow(
        rf_cm,
        x=["No Flood (0)", "Flood (1)"],
        y=["No Flood (0)", "Flood (1)"],
        text_auto=True,
        color_continuous_scale=[[0, "#FFFFFF"], [0.25, "#EBF3FA"], [0.65, "#4F8FC0"], [1.0, "#26648E"]],
        labels=dict(x="Predicted Class", y="Actual Truth"),
    )
    cm_fig.update_layout(
        height=295,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="#FFFFFF",
    )
    st.plotly_chart(cm_fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Retrain Model Form
with st.expander("⚙️ Deliberate Model Retraining & Hyperparameter Tuning Workbench"):
    st.write("Tune Random Forest hyperparameters and trigger deliberate offline retraining on the verified dataset:")
    t1, t2 = st.columns(2)
    with t1:
        retrain_trees = st.slider("Number of Estimators (Trees):", 50, 300, 200, 25)
    with t2:
        retrain_depth = st.slider("Max Tree Depth:", 4, 16, 10, 1)

    if st.button("Execute Deliberate Model Retraining"):
        with st.spinner("Executing model retraining and computing cross-validation metrics..."):
            train_and_evaluate_models(save_artifacts=True, rf_n_estimators=retrain_trees, rf_max_depth=retrain_depth)
            st.cache_resource.clear()
            st.success("Model pipeline retrained and saved to disk. Reload the page to reflect new weights.")

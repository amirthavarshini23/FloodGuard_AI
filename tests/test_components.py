"""
Unit & Integration Test Suite for FloodGuard AI
Tests data loader, schema inspection, preprocessing, pipeline inference,
metric mathematical consistency, FastAPI prediction endpoints, and graph routing.
"""

import sys
import json
import numpy as np
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from src.config import SCENARIO_PRESETS, METRICS_PATH, MODEL_PATH
from src.data_loader import load_raw_dataset, validate_dataset, enrich_dataset
from src.model_trainer import (
    load_or_train_pipeline,
    inspect_schema,
    create_preprocessing_pipeline,
    verify_metric_consistency,
)
from src.predictor import predict_instance, validate_input_features
from src.route_optimizer import (
    EVACUATION_NETWORKS,
    build_network_graph,
    compute_evacuation_routes,
    render_folium_evacuation_map,
    inspect_road_data_availability,
    haversine_distance_km,
)
from src.map_engine import check_geographic_readiness, build_interactive_folium_map


def test_data_loader_and_schema():
    print("-> [1/7] Testing data loader & schema inspection...")
    df = load_raw_dataset()
    assert df.shape == (10000, 14), f"Unexpected shape {df.shape}"
    report = validate_dataset(df)
    assert report["is_valid"], f"Validation failed: {report['errors']}"
    assert report["total_nulls"] == 0, "Found unexpected null values"
    assert df.duplicated().sum() == 0, "Found unexpected duplicate rows"

    schema = inspect_schema(df)
    assert len(schema["feature_columns"]) == 13, f"Expected 13 features, got {len(schema['feature_columns'])}"
    assert schema["target_column"] == "Flood Occurred"
    assert len(schema["feature_metadata"]) == 13
    print("   Data loader & schema inspection passed successfully.")


def test_preprocessing_pipeline():
    print("-> [2/7] Testing preprocessing pipeline transformations...")
    df = load_raw_dataset()
    schema = inspect_schema(df)
    preprocessor = create_preprocessing_pipeline(
        schema["numerical_columns"], schema["categorical_columns"]
    )
    X = df[schema["feature_columns"]]
    X_trans = preprocessor.fit_transform(X)

    # 11 numerical + (5-1) land cover + (5-1) soil type = 11 + 4 + 4 = 19 transformed columns
    assert X_trans.shape == (10000, 19), f"Expected shape (10000, 19), got {X_trans.shape}"
    assert not np.isnan(X_trans).any(), "NaN values found in preprocessed feature matrix"
    print("   Preprocessing pipeline verified successfully (shape 10000x19, 0 NaNs).")


def test_model_inference_and_validation():
    print("-> [3/7] Testing model inference, input validation & per-class metrics...")
    pipeline, meta = load_or_train_pipeline()
    assert pipeline is not None, "Pipeline is None"
    assert "models_benchmarks" in meta, "Benchmarks missing from metadata"

    # Check primary model metrics
    rf_bench = meta["models_benchmarks"]["Random Forest (Primary)"]
    assert "class_0_metrics" in rf_bench, "Class 0 metrics missing"
    assert "class_1_metrics" in rf_bench, "Class 1 metrics missing"
    assert rf_bench["class_1_metrics"]["recall"] > 0, "Class 1 recall is 0"

    # Test validation failure case
    is_valid, errors = validate_input_features({"Rainfall (mm)": 999999.0}, meta["feature_metadata"])
    assert not is_valid, "Validation should have failed for missing/out-of-bound features"

    # Test all scenario presets
    for name, preset in SCENARIO_PRESETS.items():
        res = predict_instance(preset, pipeline, meta["feature_metadata"])
        assert 0.0 <= res["flood_probability"] <= 1.0, f"Invalid prob: {res['flood_probability']}"
        assert res["risk_tier"] in ["Low", "Moderate", "High", "Critical"], f"Invalid tier: {res['risk_tier']}"
        assert len(res["factor_contributions"]) > 0, "No factor contributions"
        assert "alert_status" in res["advisories"], "Advisory missing alert status"
        print(f"   Preset '{name[:25]}' -> Tier: {res['risk_tier']} ({res['percentage']}%)")
    print("   Model inference & validation passed successfully.")


def test_metric_mathematical_consistency():
    print("-> [4/7] Testing mathematical consistency between confusion matrices and reported metrics...")
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)

    benchmarks = meta["models_benchmarks"]
    assert len(benchmarks) >= 5, f"Expected at least 5 benchmarked models, found {len(benchmarks)}"

    for model_name, m in benchmarks.items():
        cm = m["confusion_matrix"]
        tn, fp = cm[0]
        fn, tp = cm[1]
        total = tn + fp + fn + tp

        assert total == 2000, f"Total test samples must equal 2000, got {total} for {model_name}"

        calc_acc = (tp + tn) / total
        calc_prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        calc_rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        calc_f1 = (2 * calc_prec * calc_rec / (calc_prec + calc_rec)) if (calc_prec + calc_rec) > 0 else 0.0

        assert abs(m["accuracy"] - calc_acc) <= 1e-4, f"Accuracy mismatch in {model_name}"
        assert abs(m["precision"] - calc_prec) <= 1e-4, f"Precision mismatch in {model_name}"
        assert abs(m["recall"] - calc_rec) <= 1e-4, f"Recall mismatch in {model_name}"
        assert abs(m["f1_score"] - calc_f1) <= 1e-4, f"F1 mismatch in {model_name}"

        # Macro F1 consistency
        c0_f1 = m["class_0_metrics"]["f1_score"]
        c1_f1 = m["class_1_metrics"]["f1_score"]
        calc_macro = (c0_f1 + c1_f1) / 2.0
        assert abs(m["macro_f1"] - calc_macro) <= 1e-3, f"Macro F1 mismatch in {model_name}"

        # Verify CV metrics are valid non-zero numbers
        assert 0.40 <= m["cv_accuracy_mean"] <= 0.99, f"CV accuracy out of range for {model_name}"
        assert m["cv_accuracy_std"] >= 0.0, f"CV std cannot be negative for {model_name}"

        print(f"   {model_name:<30}: CM=[[{tn},{fp}],[{fn},{tp}]] Acc={calc_acc:.4f} F1={calc_f1:.4f} [VALID]")

    print("   All metric consistency checks verified with 0 errors.")


def test_api_endpoints():
    print("-> [5/7] Testing FastAPI prediction and benchmark endpoints...")
    try:
        from backend.api.health import get_health
        from backend.api.predict import get_predict_schema, get_predict_presets, execute_prediction
        from backend.api.models import get_model_metrics
        from backend.api.dashboard import get_dashboard_summary

        # 1. Health check
        data = get_health()
        assert data["status"] == "healthy"
        assert data["dataset"]["total_records"] == 10000

        # 2. Schema and presets
        res_schema = get_predict_schema()
        assert len(res_schema["feature_columns"]) == 13

        res_presets = get_predict_presets()
        assert len(res_presets) >= 5

        # 3. Model metrics endpoint
        m_data = get_model_metrics()
        assert "models_benchmarks" in m_data
        assert "Random Forest (Primary)" in m_data["models_benchmarks"]

        # 4. Live prediction inference
        first_preset = list(SCENARIO_PRESETS.values())[0]
        sample_payload = {k: v for k, v in first_preset.items() if k != "description"}
        pred_data = execute_prediction(sample_payload)
        assert "flood_probability" in pred_data
        assert "risk_tier" in pred_data
        assert 0.0 <= pred_data["flood_probability"] <= 1.0

        # 5. Dashboard summary
        dash_data = get_dashboard_summary()
        assert dash_data["kpi"]["total_records"] == 10000

        print("   FastAPI backend endpoints verified successfully.")
    except Exception as e:
        print(f"   FastAPI endpoint test encountered error: {e}")
        raise


def test_route_optimizer():
    print("-> [6/7] Testing route optimizer, normalized cost formulation & A* algorithm...")
    # 1. Test Road Data Provenance Verification
    audit = inspect_road_data_availability()
    assert audit["has_genuine_road_network"] is False, "Unexpected road network detected"
    assert audit["demonstration_mode"] is True, "Demonstration mode should be True"

    # 2. Test Haversine heuristic
    h_dist = haversine_distance_km((26.184, 91.738), (26.126, 91.815))
    assert 5.0 < h_dist < 15.0, f"Unexpected Haversine distance: {h_dist}"

    # 3. Test Routing Across All Networks (Dijkstra and A*)
    for net_key in EVACUATION_NETWORKS.keys():
        G = build_network_graph(net_key, flood_severity_factor=1.1, risk_weight=0.65)
        assert len(G.nodes) > 0, "Graph has no nodes"
        assert len(G.edges) > 0, "Graph has no edges"

        # Check edge cost normalization
        for u, v, attr in G.edges(data=True):
            assert 0.0 <= attr["d_norm"] <= 1.0, f"d_norm {attr['d_norm']} out of bounds"
            assert 0.0 <= attr["r_norm"] <= 1.0, f"r_norm {attr['r_norm']} out of bounds"
            assert attr["cost_norm"] > 0.0, f"cost_norm {attr['cost_norm']} not positive"

        origins = [k for k, v in EVACUATION_NETWORKS[net_key]["nodes"].items() if v["type"] == "origin"]

        # Test Dijkstra
        routes_dijkstra = compute_evacuation_routes(G, origins[0], algorithm="dijkstra", risk_weight=0.65)
        assert routes_dijkstra["has_valid_routes"] is True, "Dijkstra failed to find valid routes"
        assert len(routes_dijkstra["shortest_path"]) >= 2, "Shortest path too short"
        assert len(routes_dijkstra["safe_path"]) >= 2, "Safe path too short"
        assert routes_dijkstra["safe_stats"]["total_distance_km"] > 0, "Safe distance is 0"
        assert "explanation" in routes_dijkstra and len(routes_dijkstra["explanation"]) > 0

        # Test A* Search with admissible heuristic
        routes_astar = compute_evacuation_routes(G, origins[0], algorithm="astar", risk_weight=0.65)
        assert routes_astar["has_valid_routes"] is True, "A* failed to find valid routes"
        assert len(routes_astar["safe_path"]) >= 2, "A* safe path too short"

        # Test Folium map rendering
        folium_map = render_folium_evacuation_map(net_key, G, routes_dijkstra)
        assert folium_map is not None, "Folium map rendering returned None"

    # 4. Test Disconnected Graph Handling
    sample_net = list(EVACUATION_NETWORKS.keys())[0]
    origin_test = list(EVACUATION_NETWORKS[sample_net]["nodes"].keys())[0]
    incident_edges = [
        (u, v) for u, v, _ in EVACUATION_NETWORKS[sample_net]["edges"]
        if u == origin_test or v == origin_test
    ]
    G_blocked = build_network_graph(
        sample_net,
        flood_severity_factor=1.0,
        risk_weight=0.7,
        manually_blocked_edges=incident_edges,
    )
    blocked_routes = compute_evacuation_routes(G_blocked, origin_test)
    assert blocked_routes["has_valid_routes"] is False, "Expected has_valid_routes=False for isolated origin"
    assert "No passable" in blocked_routes["safe_error"] or "No open path" in blocked_routes["shortest_error"]
    print("   Route optimizer & graph algorithm suite passed successfully.")


def test_map_engine():
    print("-> [7/7] Testing map engine & geographic readiness...")
    df = load_raw_dataset()
    enriched_df = enrich_dataset(df)
    readiness = check_geographic_readiness(enriched_df)
    assert readiness["has_coordinates"] is True, f"Geographic readiness failed: {readiness}"
    assert readiness["valid_count"] == 10000, f"Expected 10000 coordinates, got {readiness['valid_count']}"

    sample_sub = enriched_df.head(50).copy()
    sample_sub["Predicted_Probability"] = 0.65
    sample_sub["Risk_Tier"] = "High"
    sample_sub["Risk_Color"] = "#EF4444"

    f_map_obs = build_interactive_folium_map(sample_sub, color_mode="observed", cluster_markers=True)
    assert f_map_obs is not None, "Observed folium map returned None"

    f_map_pred = build_interactive_folium_map(
        sample_sub, color_mode="predicted", cluster_markers=False, selected_index=sample_sub.index[0]
    )
    assert f_map_pred is not None, "Predicted folium map returned None"
    print("   Map engine passed successfully.")


if __name__ == "__main__":
    import numpy as np
    print("=" * 75)
    print(" Running FloodGuard AI Comprehensive Automated Test Suite (7 Modules)")
    print("=" * 75)
    test_data_loader_and_schema()
    test_preprocessing_pipeline()
    test_model_inference_and_validation()
    test_metric_mathematical_consistency()
    test_api_endpoints()
    test_route_optimizer()
    test_map_engine()
    print("=" * 75)
    print(" ALL 7 TEST MODULES PASSED WITH ZERO ERRORS!")
    print("=" * 75)

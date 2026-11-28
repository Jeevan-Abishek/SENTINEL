"""
Comprehensive Verification Script for Safe / Warning / Critical State Classification.

Tests:
1. Canonical risk level threshold mapping (SAFE < 60, WARNING 60-79.9, CRITICAL >= 80).
2. Hysteresis buffering (prevents oscillating at boundary values like 59.5 or 78.5).
3. Multi-frame consecutive de-escalation confirmation gating (anti-flicker).
4. Preemptive early warning predictive override (SAFE -> WARNING when early warning active).
5. State presentation metadata and HTML badge generation.
6. Zero-lag state filtering and summary counts.
7. End-to-end RiskEngine state transitions and reset.
8. Performance benchmark (< 1 ms latency, negligible memory).
"""

import sys
import os
import time

# Ensure workspace root is in sys.path
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if WORKSPACE_ROOT not in sys.path:
    sys.path.insert(0, WORKSPACE_ROOT)

from sentinel.app.risk.models import RiskLevel, RiskConfig
from sentinel.app.risk.rules import (
    STATE_PRESENTATION_METADATA,
    get_state_presentation,
    format_state_pill_html,
    classify_risk_state,
    filter_items_by_state,
    summarize_state_counts,
)
from sentinel.app.risk.engine import RiskEngine
from sentinel.app.analytics.models import (
    DensityResult,
    OccupancyResult,
    MovementResult,
    FlowResult,
    BottleneckResult,
)


def test_canonical_mapping():
    print("[TEST 1] Canonical Risk Level Mapping...")
    # SAFE: < 60.0
    state = classify_risk_state(risk_score=45.0, previous_state=RiskLevel.SAFE)
    assert state == RiskLevel.SAFE, f"Expected SAFE, got {state}"

    # WARNING: 60.0 - 79.9
    state = classify_risk_state(risk_score=65.0, previous_state=RiskLevel.SAFE)
    assert state == RiskLevel.WARNING, f"Expected WARNING, got {state}"

    # CRITICAL: >= 80.0
    state = classify_risk_state(risk_score=85.0, previous_state=RiskLevel.SAFE)
    assert state == RiskLevel.CRITICAL, f"Expected CRITICAL, got {state}"
    print("  ✓ Canonical mapping passed!")


def test_hysteresis_buffering():
    print("[TEST 2] Hysteresis Buffering (buffer = 3.0)...")
    # Escalation is immediate
    state = classify_risk_state(
        risk_score=80.5,
        previous_state=RiskLevel.WARNING,
        critical_threshold=80.0,
        hysteresis_buffer=3.0,
    )
    assert state == RiskLevel.CRITICAL, f"Expected immediate escalation to CRITICAL, got {state}"

    # De-escalation buffer test: dropping from CRITICAL (80.0) to 78.0
    # Threshold for leaving CRITICAL is 80.0 - 3.0 = 77.0.
    # At 78.0, it is still within the hysteresis buffer, so it must stay CRITICAL!
    state = classify_risk_state(
        risk_score=78.0,
        previous_state=RiskLevel.CRITICAL,
        critical_threshold=80.0,
        hysteresis_buffer=3.0,
        consecutive_confirmations=1,
        required_deescalation_frames=2,
    )
    assert state == RiskLevel.CRITICAL, f"Expected CRITICAL due to hysteresis buffer, got {state}"

    # Similar for WARNING -> SAFE: warning_threshold = 60.0, buffer = 3.0 -> boundary is 57.0.
    # At 58.5, it must stay WARNING!
    state = classify_risk_state(
        risk_score=58.5,
        previous_state=RiskLevel.WARNING,
        warning_threshold=60.0,
        hysteresis_buffer=3.0,
        consecutive_confirmations=1,
        required_deescalation_frames=2,
    )
    assert state == RiskLevel.WARNING, f"Expected WARNING due to hysteresis buffer, got {state}"
    print("  ✓ Hysteresis buffering passed!")


def test_consecutive_deescalation_confirmation():
    print("[TEST 3] Consecutive De-escalation Confirmation Gating...")
    # Score drops below hysteresis boundary (e.g., 75.0 < 77.0), but required_deescalation_frames = 2.
    # Frame 1: consecutive_confirmations = 1 (< 2) -> stays CRITICAL
    state1 = classify_risk_state(
        risk_score=75.0,
        previous_state=RiskLevel.CRITICAL,
        critical_threshold=80.0,
        hysteresis_buffer=3.0,
        consecutive_confirmations=1,
        required_deescalation_frames=2,
    )
    assert state1 == RiskLevel.CRITICAL, f"Frame 1: Expected CRITICAL holding, got {state1}"

    # Frame 2: consecutive_confirmations = 2 (>= 2) -> now de-escalates to WARNING!
    state2 = classify_risk_state(
        risk_score=75.0,
        previous_state=RiskLevel.CRITICAL,
        critical_threshold=80.0,
        hysteresis_buffer=3.0,
        consecutive_confirmations=2,
        required_deescalation_frames=2,
    )
    assert state2 == RiskLevel.WARNING, f"Frame 2: Expected de-escalation to WARNING, got {state2}"

    # Similarly from WARNING to SAFE with consecutive confirmations
    # Frame 1: score 55.0 (< 57.0), confirmations = 1 (< 2) -> stays WARNING
    state_w1 = classify_risk_state(
        risk_score=55.0,
        previous_state=RiskLevel.WARNING,
        warning_threshold=60.0,
        hysteresis_buffer=3.0,
        consecutive_confirmations=1,
        required_deescalation_frames=2,
    )
    assert state_w1 == RiskLevel.WARNING, f"Expected WARNING holding, got {state_w1}"

    # Frame 2: score 55.0, confirmations = 2 -> de-escalates to SAFE
    state_w2 = classify_risk_state(
        risk_score=55.0,
        previous_state=RiskLevel.WARNING,
        warning_threshold=60.0,
        hysteresis_buffer=3.0,
        consecutive_confirmations=2,
        required_deescalation_frames=2,
    )
    assert state_w2 == RiskLevel.SAFE, f"Expected SAFE after 2 confirmations, got {state_w2}"
    print("  ✓ Consecutive de-escalation confirmation passed!")


def test_early_warning_predictive_override():
    print("[TEST 4] Predictive Early Warning Override...")
    # A low risk score of 45 normally yields SAFE, but with predictive early warning -> WARNING
    state = classify_risk_state(
        risk_score=45.0,
        previous_state=RiskLevel.SAFE,
        is_early_warning=True,
    )
    assert state == RiskLevel.WARNING, f"Expected WARNING via early warning override, got {state}"

    # But if risk score is already CRITICAL (85.0), early warning does not demote it
    state_crit = classify_risk_state(
        risk_score=85.0,
        previous_state=RiskLevel.SAFE,
        is_early_warning=True,
    )
    assert state_crit == RiskLevel.CRITICAL, f"Expected CRITICAL to take precedence, got {state_crit}"
    print("  ✓ Early warning override passed!")


def test_presentation_metadata_and_html():
    print("[TEST 5] State Presentation Metadata and HTML Pills...")
    for level, expected_color in [
        (RiskLevel.SAFE, "#2E7D32"),
        (RiskLevel.WARNING, "#E65100"),
        (RiskLevel.CRITICAL, "#C62828"),
    ]:
        meta = get_state_presentation(level)
        assert meta["color"] == expected_color, f"Mismatch color for {level}: {meta['color']}"
        pill = format_state_pill_html(level)
        assert expected_color in pill, f"Color {expected_color} missing in HTML pill: {pill}"
        assert meta["label"] in pill, f"Label {meta['label']} missing in HTML pill: {pill}"

    # Check string input handling
    meta_str = get_state_presentation("critical")
    assert meta_str["color"] == "#C62828"
    print("  ✓ Presentation metadata and HTML pills passed!")


def test_filtering_and_summaries():
    print("[TEST 6] Filtering and Summaries...")
    items = [
        {"id": "zone_1", "state": "SAFE"},
        {"id": "zone_2", "state": "WARNING"},
        {"id": "zone_3", "state": "CRITICAL"},
        {"id": "zone_4", "state": "SAFE"},
        {"id": "zone_5", "state": "CRITICAL"},
    ]

    all_items = filter_items_by_state(items, "ALL")
    assert len(all_items) == 5, f"Expected 5 items, got {len(all_items)}"

    crit_items = filter_items_by_state(items, "CRITICAL")
    assert len(crit_items) == 2, f"Expected 2 critical items, got {len(crit_items)}"

    warn_items = filter_items_by_state(items, "WARNING")
    assert len(warn_items) == 1, f"Expected 1 warning item, got {len(warn_items)}"

    safe_items = filter_items_by_state(items, "SAFE")
    assert len(safe_items) == 2, f"Expected 2 safe items, got {len(safe_items)}"

    counts = summarize_state_counts(items)
    assert counts["total"] == 5
    assert counts["safe"] == 2
    assert counts["warning"] == 1
    assert counts["critical"] == 2
    print("  ✓ Filtering and summaries passed!")


def test_risk_engine_integration():
    print("[TEST 7] RiskEngine State Lifecycle & Assessment...")
    engine = RiskEngine(config=RiskConfig(temporal_smoothing=0.0, consecutive_deescalation_frames=2))
    assert engine.previous_levels.get("overall", RiskLevel.SAFE) == RiskLevel.SAFE

    t0 = time.time()
    # Assess nominal crowd
    density = DensityResult(
        zone_id="overall",
        timestamp=t0,
        avg_density=0.1,
        max_density=0.1,
        trend_label="stable",
    )
    occupancy = OccupancyResult(
        zone_id="overall",
        timestamp=t0,
        current_count=10,
        capacity=100,
        occupancy_ratio=0.1,
        status="safe",
    )
    movement = MovementResult(
        zone_id="overall",
        timestamp=t0,
        avg_speed=1.2,
        speed_trend="stable",
    )
    flow = FlowResult(
        zone_id="overall",
        timestamp=t0,
        flow_rate=1.0,
        entry_flow=2.0,
        exit_flow=2.0,
        net_flow=0.0,
    )
    bottleneck = BottleneckResult(
        zone_id="overall",
        timestamp=t0,
        bottleneck_score=0.05,
        is_bottleneck=False,
    )

    assessment = engine.assess(
        zone_id="overall",
        timestamp=t0,
        density_result=density,
        occupancy_result=occupancy,
        movement_result=movement,
        flow_result=flow,
        bottleneck_result=bottleneck,
    )
    assert assessment.risk_level == RiskLevel.SAFE, f"Expected SAFE, got {assessment.risk_level}"
    assert engine.previous_levels.get("overall") == RiskLevel.SAFE

    # Trigger critical crowd (all factors elevated)
    t1 = t0 + 1.0
    crit_density = DensityResult(
        zone_id="overall",
        timestamp=t1,
        avg_density=4.5,
        max_density=4.5,
        trend_label="surging",
        risk_score=95.0,
    )
    crit_occupancy = OccupancyResult(
        zone_id="overall",
        timestamp=t1,
        current_count=190,
        capacity=100,
        occupancy_ratio=1.9,
        status="critical",
        risk_score=95.0,
    )
    crit_movement = MovementResult(
        zone_id="overall",
        timestamp=t1,
        avg_speed=0.05,
        speed_trend="slowing",
        risk_score=90.0,
    )
    crit_flow = FlowResult(
        zone_id="overall",
        timestamp=t1,
        flow_rate=18.0,
        entry_flow=45.0,
        exit_flow=2.0,
        net_flow=43.0,
        risk_score=90.0,
    )
    crit_bottleneck = BottleneckResult(
        zone_id="overall",
        timestamp=t1,
        bottleneck_score=0.95,
        is_bottleneck=True,
        risk_score=95.0,
    )

    assessment_crit = engine.assess(
        zone_id="overall",
        timestamp=t1,
        density_result=crit_density,
        occupancy_result=crit_occupancy,
        movement_result=crit_movement,
        flow_result=crit_flow,
        bottleneck_result=crit_bottleneck,
    )
    assert assessment_crit.risk_level == RiskLevel.CRITICAL, f"Expected CRITICAL, got {assessment_crit.risk_level}"
    assert engine.previous_levels.get("overall") == RiskLevel.CRITICAL

    # Reset
    engine.reset_state()
    assert engine.previous_levels.get("overall", RiskLevel.SAFE) == RiskLevel.SAFE
    assert len(engine.deescalation_counters) == 0
    print("  ✓ RiskEngine integration passed!")


def test_safe_warning_alert_edge_cases():
    print("[TEST 9] SAFE / WARNING / ALERT Edge Cases & Boundary Conditions...")
    import math

    # 1. Exact Boundary Conditions
    # Exactly on warning threshold (60.0) -> WARNING
    assert classify_risk_state(60.0) == RiskLevel.WARNING, "Exact boundary 60.0 must be WARNING"
    # Just below warning threshold (59.99) -> SAFE
    assert classify_risk_state(59.99) == RiskLevel.SAFE, "59.99 must be SAFE"
    # Exactly on critical threshold (80.0) -> CRITICAL
    assert classify_risk_state(80.0) == RiskLevel.CRITICAL, "Exact boundary 80.0 must be CRITICAL"
    # Just below critical threshold (79.99) -> WARNING
    assert classify_risk_state(79.99) == RiskLevel.WARNING, "79.99 must be WARNING"

    # 2. RiskLevel.from_str() robustness
    assert RiskLevel.from_str("ALERT") == RiskLevel.CRITICAL, "ALERT string must map to CRITICAL"
    assert RiskLevel.from_str("alert") == RiskLevel.CRITICAL, "alert string must map to CRITICAL"
    assert RiskLevel.from_str("EMERGENCY") == RiskLevel.CRITICAL, "EMERGENCY string must map to CRITICAL"
    assert RiskLevel.from_str("warning") == RiskLevel.WARNING, "warning string must map to WARNING"
    assert RiskLevel.from_str("high") == RiskLevel.WARNING, "high string must map to WARNING"
    assert RiskLevel.from_str("safe") == RiskLevel.SAFE, "safe string must map to SAFE"
    assert RiskLevel.from_str(None) == RiskLevel.SAFE, "None must map to SAFE"
    assert RiskLevel.from_str("") == RiskLevel.SAFE, "Empty string must map to SAFE"

    # 3. get_state_presentation() robustness
    alert_meta = get_state_presentation("ALERT")
    assert alert_meta["label"] == "ALERT", "ALERT metadata label must be ALERT"
    assert alert_meta["icon"] == "🚨", "ALERT icon must be 🚨"
    assert alert_meta["pill_class"] == "status-critical", "ALERT pill_class must be status-critical"

    emerg_meta = get_state_presentation("EMERGENCY")
    assert emerg_meta["label"] == "EMERGENCY"

    assert get_state_presentation(None)["label"] == "SAFE"
    assert get_state_presentation("")["label"] == "SAFE"

    # 4. Bad / Extreme numeric values in classify_risk_state
    assert classify_risk_state(-15.0) == RiskLevel.SAFE, "Negative risk score must clamp safely to SAFE"
    assert classify_risk_state(999.0) == RiskLevel.CRITICAL, "Super-high score must clamp safely to CRITICAL"
    assert classify_risk_state(float("nan")) == RiskLevel.SAFE, "NaN score must safely evaluate to SAFE"
    assert classify_risk_state(float("inf")) == RiskLevel.SAFE, "Inf score must safely evaluate to SAFE"

    # 5. previous_state with 'ALERT' string maintains hysteresis
    h_state = classify_risk_state(risk_score=78.0, previous_state="ALERT")
    assert h_state == RiskLevel.CRITICAL, f"Expected CRITICAL holding for previous_state='ALERT' at score 78.0, got {h_state}"

    # 6. summarize_state_counts with ALERT items (NEVER counts as safe)
    mixed_items = [
        {"id": "a1", "status": "ALERT"},
        {"id": "a2", "risk_level": "alert"},
        {"id": "a3", "status": "SAFE"},
        {"id": "a4", "risk_level": "warning"},
    ]
    counts = summarize_state_counts(mixed_items)
    assert counts["alert"] == 2, f"Expected 2 alerts, got {counts['alert']}"
    assert counts["critical"] == 2, f"Expected 2 criticals, got {counts['critical']}"
    assert counts["safe"] == 1, f"Expected 1 safe, got {counts['safe']}"
    assert counts["warning"] == 1, f"Expected 1 warning, got {counts['warning']}"

    # 7. filter_items_by_state with ALERT
    filtered_alerts = filter_items_by_state(mixed_items, "ALERT")
    assert len(filtered_alerts) == 3, f"Expected 3 non-safe items in ALERT filter, got {len(filtered_alerts)}"

    print("  ✓ SAFE / WARNING / ALERT edge cases & boundary conditions passed!")


def test_alert_lifecycle_and_deduplication():
    print("[TEST 10] Alert Lifecycle & Cooldown Deduplication...")
    from sentinel.app.alerts.manager import EarlyWarningAlertManager, EarlyWarningConfig
    from sentinel.app.alerts.early_warning import EarlyWarningProjection, EarlyWarningAccuracyStatus, EarlyWarningSeverity

    cfg = EarlyWarningConfig(cooldown_seconds=30.0)
    mgr = EarlyWarningAlertManager(cfg)

    t0 = 1000.0
    proj1 = EarlyWarningProjection(
        zone_id="gate_north",
        timestamp=t0,
        projected_density_5min=4.2,
        estimated_lead_minutes=4.0,
        confidence_score=0.88,
        accuracy_status=EarlyWarningAccuracyStatus.HIGH_CONFIDENCE,
        is_early_warning=True,
        severity=EarlyWarningSeverity.WARNING,
        primary_driver="density_slope",
        reason="Surge approaching gate",
        steward_action="Regulate turnstiles",
    )

    alert1 = mgr.process_projection(proj1)
    assert alert1 is not None, "Alert 1 must be emitted"
    assert alert1.status == "ACTIVE"
    assert not alert1.acknowledged

    # Immediate second call for same zone -> updates existing, does not create duplicate
    proj2 = EarlyWarningProjection(
        zone_id="gate_north",
        timestamp=t0 + 5.0,
        projected_density_5min=4.4,
        estimated_lead_minutes=3.8,
        confidence_score=0.90,
        accuracy_status=EarlyWarningAccuracyStatus.HIGH_CONFIDENCE,
        is_early_warning=True,
        severity=EarlyWarningSeverity.CRITICAL,
        primary_driver="density_slope",
        reason="Updated surge",
        steward_action="Open auxiliary egress",
    )
    alert2 = mgr.process_projection(proj2)
    assert alert2 is not None
    assert alert2.id == alert1.id, "Must update existing active alert, not spawn duplicate"
    assert alert2.severity == EarlyWarningSeverity.CRITICAL

    # Acknowledge
    assert mgr.acknowledge_alert(alert1.id, operator_id="OP-TEST-01")
    assert alert1.acknowledged is True
    assert alert1.status == "ACKNOWLEDGED"

    # Resolve
    assert mgr.resolve_alert(alert1.id, operator_id="OP-TEST-01")
    assert alert1.resolved is True
    assert alert1.status == "RESOLVED"
    assert alert1.id not in mgr.active_alerts

    # Keyword argument flexibility test (safe against TypeError)
    alert_kw = mgr.process_projection(
        projection=3.5,
        zone_id="scene_overall",
        current_density=2.0,
        timestamp=t0 + 40.0,
    )
    # Shouldn't raise TypeError
    print("  ✓ Alert lifecycle, deduplication, and keyword flexibility passed!")


def test_performance_microbenchmark():
    print("[TEST 8] Performance Micro-Benchmark (10,000 iterations)...")
    start = time.perf_counter()
    state = RiskLevel.SAFE
    for i in range(10000):
        score = 50.0 + (i % 45)  # Ranges 50 to 95
        state = classify_risk_state(
            risk_score=score,
            previous_state=state,
        )
        _ = get_state_presentation(state)
        _ = format_state_pill_html(state)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    print(f"  ✓ 10,000 classifications & HTML generations completed in {elapsed_ms:.2f} ms ({elapsed_ms / 10000.0 * 1000.0:.3f} µs/op)")
    assert elapsed_ms < 500.0, f"Benchmark too slow: {elapsed_ms} ms"


if __name__ == "__main__":
    print("=" * 60)
    print("SENTINEL: Safe / Warning / Critical State Classification Verification")
    print("=" * 60)
    test_canonical_mapping()
    test_hysteresis_buffering()
    test_consecutive_deescalation_confirmation()
    test_early_warning_predictive_override()
    test_presentation_metadata_and_html()
    test_filtering_and_summaries()
    test_risk_engine_integration()
    test_performance_microbenchmark()
    test_safe_warning_alert_edge_cases()
    test_alert_lifecycle_and_deduplication()
    print("=" * 60)
    print("ALL TESTS PASSED SUCCESSFULLY! (Zero errors, high throughput)")
    print("=" * 60)

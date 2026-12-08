"""
Task 3: SOH Error Sensitivity Analysis - Validation Tests

Validates that controlled bias experiments maintain physical consistency.
"""

import sys
from pathlib import Path
import numpy as np

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from src.bms_interface.task3_interface import Task3HealthInterface, SOHScenario
from src.bms_interface.soh_trace_adapter import SOHTraceAdapter
from src.environment.health_model import HealthDegradationModel


def test_scenario_definitions():
    """Test that all scenarios are properly defined."""
    print("TEST 1: Scenario Definitions")
    print("-" * 70)

    expected_scenarios = ["TRUE_SOH", "LSTM_SOH", "NEGATIVE_BIAS_1PP",
                         "NEGATIVE_BIAS_3PP", "NEGATIVE_BIAS_5PP"]

    actual_scenarios = [s.value for s in SOHScenario]

    print(f"Expected: {expected_scenarios}")
    print(f"Actual: {actual_scenarios}")

    if set(actual_scenarios) == set(expected_scenarios):
        print("✓ PASS: All scenarios defined correctly")
        return True
    else:
        print("✗ FAIL: Scenario mismatch")
        return False


def test_soh_bounds():
    """Test that SOH values remain within [0, 1] bounds."""
    print("\nTEST 2: SOH Bounds Validation")
    print("-" * 70)

    # Mock health model
    class MockHealthModel:
        def get_health_state(self):
            return {"battery_soh": 1.0, "motor1_soh": 1.0, "motor2_soh": 1.0}

    # Mock BMS trace with high SOH
    class MockSOHTrace:
        def get_soh(self, time):
            return 0.95  # 95% SOH

    health_model = MockHealthModel()
    soh_trace = MockSOHTrace()

    test_scenarios = [
        (SOHScenario.LSTM_SOH, 0.95),
        (SOHScenario.NEGATIVE_BIAS_1PP, 0.94),
        (SOHScenario.NEGATIVE_BIAS_3PP, 0.92),
        (SOHScenario.NEGATIVE_BIAS_5PP, 0.90),
    ]

    all_passed = True

    for scenario, expected_soh in test_scenarios:
        interface = Task3HealthInterface(health_model, scenario, soh_trace)
        health_state = interface.get_health_state(0.0)
        ems_soh = health_state["battery_soh"]

        print(f"{scenario.value:20s} → EMS SOH: {ems_soh:.4f} (expected ~{expected_soh:.4f})")

        if not (0.0 <= ems_soh <= 1.0):
            print(f"  ✗ FAIL: SOH {ems_soh} out of bounds [0, 1]")
            all_passed = False
        elif abs(ems_soh - expected_soh) > 0.001:
            print(f"  ✗ FAIL: Expected {expected_soh}, got {ems_soh}")
            all_passed = False
        else:
            print(f"  ✓ PASS")

    if all_passed:
        print("\n✓ PASS: All SOH values within bounds")
    else:
        print("\n✗ FAIL: Some SOH values out of bounds or incorrect")

    return all_passed


def test_true_soh_independence():
    """Test that physical SOH is independent of scenario."""
    print("\nTEST 3: Physical SOH Independence")
    print("-" * 70)

    class MockHealthModel:
        def __init__(self):
            self.soh = 0.98

        def get_health_state(self):
            return {"battery_soh": self.soh, "motor1_soh": 1.0, "motor2_soh": 1.0}

    class MockSOHTrace:
        def get_soh(self, time):
            return 0.90

    health_model = MockHealthModel()
    soh_trace = MockSOHTrace()

    true_soh_values = []

    for scenario in SOHScenario:
        if scenario == SOHScenario.TRUE_SOH:
            interface = Task3HealthInterface(health_model, scenario, None)
        else:
            interface = Task3HealthInterface(health_model, scenario, soh_trace)

        # Get EMS observation
        health_state = interface.get_health_state(0.0)
        ems_soh = health_state["battery_soh"]

        # Get true SOH
        true_soh = interface.get_true_battery_soh()
        true_soh_values.append(true_soh)

        print(f"{scenario.value:20s} → EMS: {ems_soh:.4f}, True: {true_soh:.4f}")

    # Check all true SOH values are identical
    if len(set(np.round(true_soh_values, 6))) == 1:
        print(f"\n✓ PASS: Physical SOH identical across all scenarios ({true_soh_values[0]:.6f})")
        return True
    else:
        print(f"\n✗ FAIL: Physical SOH varies across scenarios: {true_soh_values}")
        return False


def test_bias_application():
    """Test that bias is applied correctly."""
    print("\nTEST 4: Bias Application")
    print("-" * 70)

    class MockHealthModel:
        def get_health_state(self):
            return {"battery_soh": 1.0, "motor1_soh": 1.0, "motor2_soh": 1.0}

    class MockSOHTrace:
        def get_soh(self, time):
            return 0.95

    health_model = MockHealthModel()
    soh_trace = MockSOHTrace()

    base_soh = 0.95
    expected_values = {
        SOHScenario.LSTM_SOH: 0.95,
        SOHScenario.NEGATIVE_BIAS_1PP: 0.94,
        SOHScenario.NEGATIVE_BIAS_3PP: 0.92,
        SOHScenario.NEGATIVE_BIAS_5PP: 0.90,
    }

    all_passed = True

    for scenario, expected in expected_values.items():
        interface = Task3HealthInterface(health_model, scenario, soh_trace)
        health_state = interface.get_health_state(0.0)
        ems_soh = health_state["battery_soh"]

        error = abs(ems_soh - expected)

        if error < 1e-6:
            print(f"{scenario.value:20s} → {ems_soh:.4f} ✓ PASS")
        else:
            print(f"{scenario.value:20s} → {ems_soh:.4f} ✗ FAIL (expected {expected:.4f})")
            all_passed = False

    if all_passed:
        print("\n✓ PASS: All biases applied correctly")
    else:
        print("\n✗ FAIL: Some biases incorrect")

    return all_passed


def test_motor_soh_always_physical():
    """Test that motor SOH always comes from physical model."""
    print("\nTEST 5: Motor SOH Always Physical")
    print("-" * 70)

    class MockHealthModel:
        def get_health_state(self):
            return {"battery_soh": 0.98, "motor1_soh": 0.95, "motor2_soh": 0.93}

    class MockSOHTrace:
        def get_soh(self, time):
            return 0.85  # Different from physical

    health_model = MockHealthModel()
    soh_trace = MockSOHTrace()

    all_passed = True

    for scenario in SOHScenario:
        if scenario == SOHScenario.TRUE_SOH:
            interface = Task3HealthInterface(health_model, scenario, None)
        else:
            interface = Task3HealthInterface(health_model, scenario, soh_trace)

        health_state = interface.get_health_state(0.0)

        motor1_soh = health_state["motor1_soh"]
        motor2_soh = health_state["motor2_soh"]

        if motor1_soh == 0.95 and motor2_soh == 0.93:
            print(f"{scenario.value:20s} → Motor1: {motor1_soh:.2f}, Motor2: {motor2_soh:.2f} ✓")
        else:
            print(f"{scenario.value:20s} → Motor1: {motor1_soh:.2f}, Motor2: {motor2_soh:.2f} ✗ FAIL")
            all_passed = False

    if all_passed:
        print("\n✓ PASS: Motor SOH always from physical model")
    else:
        print("\n✗ FAIL: Motor SOH modified by scenario")

    return all_passed


def main():
    """Run all validation tests."""
    print("=" * 70)
    print("TASK 3: VALIDATION TESTS")
    print("=" * 70)
    print()

    tests = [
        test_scenario_definitions,
        test_soh_bounds,
        test_true_soh_independence,
        test_bias_application,
        test_motor_soh_always_physical,
    ]

    results = []
    for test in tests:
        try:
            passed = test()
            results.append(passed)
        except Exception as e:
            print(f"\n✗ TEST FAILED WITH EXCEPTION: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)

    print("\n" + "=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    print(f"Tests passed: {sum(results)}/{len(results)}")

    if all(results):
        print("✓ ALL TESTS PASSED")
    else:
        print("✗ SOME TESTS FAILED")

    return all(results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

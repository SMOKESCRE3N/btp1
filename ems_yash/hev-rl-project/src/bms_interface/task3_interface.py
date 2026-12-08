"""
Task 3: SOH Error Sensitivity Analysis - Extended Health Interface

Extends BMSHealthInterface to support controlled SOH bias experiments.

Scenarios:
  A. TRUE_SOH: EMS receives physical SOH (baseline)
  B. LSTM_SOH: EMS receives BMS trace prediction
  C. NEGATIVE_BIAS_1PP: EMS receives SOH_est - 0.01
  D. NEGATIVE_BIAS_3PP: EMS receives SOH_est - 0.03
  E. NEGATIVE_BIAS_5PP: EMS receives SOH_est - 0.05

Critical: Physical battery always uses SOH_true regardless of scenario.
"""

from __future__ import annotations
from typing import TYPE_CHECKING, Optional
from enum import Enum

if TYPE_CHECKING:
    from ..environment.health_model import HealthDegradationModel
    from .soh_trace_adapter import SOHTraceAdapter


class SOHScenario(Enum):
    """SOH estimation scenarios for Task 3 sensitivity analysis."""
    TRUE_SOH = "TRUE_SOH"                    # Baseline: physical SOH
    LSTM_SOH = "LSTM_SOH"                    # BMS trace prediction
    NEGATIVE_BIAS_1PP = "NEGATIVE_BIAS_1PP"  # BMS - 1%
    NEGATIVE_BIAS_3PP = "NEGATIVE_BIAS_3PP"  # BMS - 3%
    NEGATIVE_BIAS_5PP = "NEGATIVE_BIAS_5PP"  # BMS - 5%


class Task3HealthInterface:
    """
    Extended health interface for Task 3 sensitivity analysis.

    Supports controlled SOH bias experiments while maintaining
    physical SOH independence.

    Parameters
    ----------
    health_model : HealthDegradationModel
        Physical health degradation model
    scenario : SOHScenario
        SOH scenario for this experiment
    soh_trace_adapter : SOHTraceAdapter, optional
        BMS trace adapter (required for LSTM-based scenarios)
    """

    def __init__(
        self,
        health_model: HealthDegradationModel,
        scenario: SOHScenario = SOHScenario.TRUE_SOH,
        soh_trace_adapter: Optional[SOHTraceAdapter] = None,
    ):
        self.health_model = health_model
        self.scenario = scenario
        self.soh_trace_adapter = soh_trace_adapter

        # Validate BMS-based scenarios
        if scenario != SOHScenario.TRUE_SOH and soh_trace_adapter is None:
            raise ValueError(
                f"{scenario.value} requires soh_trace_adapter"
            )

    def get_health_state(self, simulation_time: float = 0.0) -> dict[str, float]:
        """
        Return health state for EMS with scenario-specific SOH.

        Parameters
        ----------
        simulation_time : float
            Current simulation time in seconds

        Returns
        -------
        dict
            Health state with scenario-modified battery_soh
        """

        # Always get true physical state
        true_state = self.health_model.get_health_state()

        if self.scenario == SOHScenario.TRUE_SOH:
            # Baseline: EMS sees true physical SOH
            return true_state

        # Get BMS estimate for LSTM-based scenarios
        bms_soh = self.soh_trace_adapter.get_soh(simulation_time)

        if self.scenario == SOHScenario.LSTM_SOH:
            # EMS sees unmodified BMS prediction
            ems_soh = bms_soh

        elif self.scenario == SOHScenario.NEGATIVE_BIAS_1PP:
            # EMS sees BMS - 1%
            ems_soh = bms_soh - 0.01

        elif self.scenario == SOHScenario.NEGATIVE_BIAS_3PP:
            # EMS sees BMS - 3%
            ems_soh = bms_soh - 0.03

        elif self.scenario == SOHScenario.NEGATIVE_BIAS_5PP:
            # EMS sees BMS - 5%
            ems_soh = bms_soh - 0.05

        else:
            raise ValueError(f"Unknown scenario: {self.scenario}")

        # Clamp to physically valid bounds [0, 1]
        ems_soh = max(0.0, min(1.0, ems_soh))

        return {
            "battery_soh": ems_soh,  # Scenario-modified for EMS
            "motor1_soh": true_state["motor1_soh"],  # Always physical
            "motor2_soh": true_state["motor2_soh"],  # Always physical
        }

    def get_true_battery_soh(self) -> float:
        """Always return true physical battery SOH."""
        return self.health_model.get_health_state()["battery_soh"]

    def get_scenario_info(self) -> dict:
        """Return scenario metadata for logging."""
        return {
            "scenario": self.scenario.value,
            "description": self._get_scenario_description()
        }

    def _get_scenario_description(self) -> str:
        """Get human-readable scenario description."""
        descriptions = {
            SOHScenario.TRUE_SOH: "EMS receives true physical SOH (baseline)",
            SOHScenario.LSTM_SOH: "EMS receives BMS LSTM prediction",
            SOHScenario.NEGATIVE_BIAS_1PP: "EMS receives BMS prediction - 1%",
            SOHScenario.NEGATIVE_BIAS_3PP: "EMS receives BMS prediction - 3%",
            SOHScenario.NEGATIVE_BIAS_5PP: "EMS receives BMS prediction - 5%",
        }
        return descriptions.get(self.scenario, "Unknown scenario")

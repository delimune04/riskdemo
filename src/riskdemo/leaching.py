"""Soil leaching to groundwater (ASTM E2081 / RBCA Tool Kit form).

LF   = K_sw * SAM / LDF                         [(mg/L water) / (mg/kg soil)]
K_sw = rho_s / (theta_ws + k_s * rho_s + H * theta_as)
k_s  = f_oc * K_oc
SAM  = L1 / L2       (optional soil attenuation; 1 when not used)
LDF  = 1 + V_gw * delta_gw / (I * W)
delta_gw (mixing zone) = min(b, sqrt(0.0112 * W**2) + b * (1 - exp(-I * W / (V_gw * b))))

Units: rho_s kg/L, K_oc L/kg, H dimensionless, V_gw and I in cm/yr, W and b in cm.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SoilColumn:
    rho_s: float = 1.7        # soil dry bulk density, kg/L
    theta_ws: float = 0.12    # volumetric water content, vadose zone
    theta_as: float = 0.26    # volumetric air content, vadose zone
    f_oc: float = 0.01        # fraction organic carbon
    infiltration_cm_yr: float = 30.0
    darcy_velocity_cm_yr: float = 2500.0
    source_width_cm: float = 1500.0
    aquifer_thickness_cm: float = 200.0
    l1_cm: float | None = None  # thickness of affected soil (for SAM)
    l2_cm: float | None = None  # depth from top of affected soil to water table (for SAM)

    def __post_init__(self) -> None:
        for name in ("rho_s", "infiltration_cm_yr", "darcy_velocity_cm_yr", "source_width_cm", "aquifer_thickness_cm"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        for name in ("theta_ws", "theta_as", "f_oc"):
            if not 0 <= getattr(self, name) < 1:
                raise ValueError(f"{name} must be between 0 and 1")
        if (self.l1_cm is None) != (self.l2_cm is None):
            raise ValueError("give both l1_cm and l2_cm, or neither")
        if self.l1_cm is not None and not 0 < self.l1_cm <= self.l2_cm:
            raise ValueError("need 0 < l1_cm <= l2_cm")


def mixing_zone_thickness(c: SoilColumn) -> float:
    w, b, i, v = c.source_width_cm, c.aquifer_thickness_cm, c.infiltration_cm_yr, c.darcy_velocity_cm_yr
    delta = math.sqrt(0.0112 * w**2) + b * (1 - math.exp(-i * w / (v * b)))
    return min(b, delta)


def dilution_factor(c: SoilColumn) -> float:
    return 1 + c.darcy_velocity_cm_yr * mixing_zone_thickness(c) / (c.infiltration_cm_yr * c.source_width_cm)


def soil_water_partition(c: SoilColumn, koc: float, henry: float) -> float:
    if koc < 0 or henry < 0:
        raise ValueError("koc and henry cannot be negative")
    k_s = c.f_oc * koc
    return c.rho_s / (c.theta_ws + k_s * c.rho_s + henry * c.theta_as)


def leaching_factor(c: SoilColumn, koc: float, henry: float) -> float:
    sam = 1.0 if c.l1_cm is None else c.l1_cm / c.l2_cm
    return soil_water_partition(c, koc, henry) * sam / dilution_factor(c)


def soil_screening_level(water_level_mg_l: float, c: SoilColumn, koc: float, henry: float) -> float:
    """Soil concentration (mg/kg) that leaches to the given groundwater level (mg/L)."""

    if water_level_mg_l <= 0:
        raise ValueError("water_level_mg_l must be positive")
    return water_level_mg_l / leaching_factor(c, koc, henry)

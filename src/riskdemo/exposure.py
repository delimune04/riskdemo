"""Resident tap-water ingestion: intake, hazard quotient, cancer risk and screening levels.

Equations follow the USEPA Regional Screening Level (RSL) resident tap-water
ingestion pathway (RAGS Part A form). Defaults are the RSL User's Guide
resident values: EF 350 d/yr, ED 6 yr child + 20 yr adult, BW 15/80 kg,
IRW 0.78/2.5 L/day, LT 70 yr. Only the ingestion route is modelled here; the
published RSL tap-water values add dermal contact (and inhalation for
volatiles), so for some chemicals they are lower than these results.
"""

from __future__ import annotations

from dataclasses import dataclass

DAYS_PER_YEAR = 365.0


@dataclass(frozen=True)
class ExposureParams:
    ef: float = 350.0        # exposure frequency, days/yr
    ed_child: float = 6.0    # exposure duration, child, yr
    ed_adult: float = 20.0   # exposure duration, adult, yr
    bw_child: float = 15.0   # body weight, child, kg
    bw_adult: float = 80.0   # body weight, adult, kg
    irw_child: float = 0.78  # water ingestion, child, L/day
    irw_adult: float = 2.5   # water ingestion, adult, L/day
    lt: float = 70.0         # lifetime, yr

    def __post_init__(self) -> None:
        for name, value in vars(self).items():
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        if self.ef > DAYS_PER_YEAR:
            raise ValueError("ef cannot exceed 365 days/yr")

    @property
    def age_adjusted_ifw(self) -> float:
        """Age-adjusted water intake factor, L/kg (summed over child and adult years)."""

        return self.ef * (
            self.ed_child * self.irw_child / self.bw_child
            + self.ed_adult * self.irw_adult / self.bw_adult
        )


def child_daily_intake(conc_mg_per_l: float, p: ExposureParams = ExposureParams()) -> float:
    """Average daily dose for the child (noncancer), mg/kg-day."""

    _check_conc(conc_mg_per_l)
    at = DAYS_PER_YEAR * p.ed_child
    return conc_mg_per_l * p.irw_child * p.ef * p.ed_child / (p.bw_child * at)


def lifetime_daily_intake(conc_mg_per_l: float, p: ExposureParams = ExposureParams()) -> float:
    """Lifetime average daily dose (cancer, age-adjusted), mg/kg-day."""

    _check_conc(conc_mg_per_l)
    return conc_mg_per_l * p.age_adjusted_ifw / (DAYS_PER_YEAR * p.lt)


def hazard_quotient(conc_mg_per_l: float, rfd: float, p: ExposureParams = ExposureParams()) -> float:
    """HQ = child dose / oral reference dose (RfD, mg/kg-day)."""

    _check_positive(rfd, "rfd")
    return child_daily_intake(conc_mg_per_l, p) / rfd


def cancer_risk(conc_mg_per_l: float, slope_factor: float, p: ExposureParams = ExposureParams()) -> float:
    """Excess lifetime cancer risk = lifetime dose x oral slope factor ((mg/kg-day)^-1)."""

    _check_positive(slope_factor, "slope_factor")
    return lifetime_daily_intake(conc_mg_per_l, p) * slope_factor


def screening_level_noncancer(rfd: float, thq: float = 1.0, p: ExposureParams = ExposureParams()) -> float:
    """Water concentration (mg/L) at which HQ equals the target hazard quotient."""

    _check_positive(rfd, "rfd")
    _check_positive(thq, "thq")
    at = DAYS_PER_YEAR * p.ed_child
    return thq * rfd * p.bw_child * at / (p.ef * p.ed_child * p.irw_child)


def screening_level_cancer(slope_factor: float, target_risk: float = 1e-6, p: ExposureParams = ExposureParams()) -> float:
    """Water concentration (mg/L) at which cancer risk equals the target risk."""

    _check_positive(slope_factor, "slope_factor")
    _check_positive(target_risk, "target_risk")
    return target_risk * DAYS_PER_YEAR * p.lt / (slope_factor * p.age_adjusted_ifw)


def _check_conc(value: float) -> None:
    if value < 0:
        raise ValueError("concentration cannot be negative")


def _check_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be positive")

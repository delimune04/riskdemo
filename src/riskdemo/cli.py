"""Command line: riskdemo --chemical benzene --conc 0.01 [--soil 1.0]"""

from __future__ import annotations

import argparse
import json

from .chemicals import CHEMICALS
from .exposure import ExposureParams, cancer_risk, hazard_quotient, screening_level_cancer, screening_level_noncancer
from .leaching import SoilColumn, leaching_factor


def run(chemical: str, conc_mg_l: float | None, soil_mg_kg: float | None, target_risk: float, thq: float) -> dict:
    if chemical not in CHEMICALS:
        raise SystemExit(f"unknown chemical {chemical!r}; choose from {sorted(CHEMICALS)}")
    chem = CHEMICALS[chemical]
    params = ExposureParams()
    out: dict = {"chemical": chemical, "source": chem["source"]}
    if soil_mg_kg is not None:
        lf = leaching_factor(SoilColumn(), chem["koc"], chem["henry"])
        out["leaching_factor_mgL_per_mgkg"] = lf
        conc_mg_l = soil_mg_kg * lf
        out["predicted_groundwater_mg_l"] = conc_mg_l
    if conc_mg_l is None:
        raise SystemExit("give --conc (mg/L) or --soil (mg/kg)")
    out["groundwater_mg_l"] = conc_mg_l
    out["hazard_quotient_child"] = hazard_quotient(conc_mg_l, chem["rfd"], params)
    out["screening_level_noncancer_mg_l"] = screening_level_noncancer(chem["rfd"], thq, params)
    if chem["sf"]:
        out["cancer_risk"] = cancer_risk(conc_mg_l, chem["sf"], params)
        out["screening_level_cancer_mg_l"] = screening_level_cancer(chem["sf"], target_risk, params)
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Groundwater ingestion risk screening demo")
    ap.add_argument("--chemical", required=True)
    ap.add_argument("--conc", type=float, help="groundwater concentration, mg/L")
    ap.add_argument("--soil", type=float, help="soil concentration, mg/kg (predicts groundwater by leaching)")
    ap.add_argument("--target-risk", type=float, default=1e-6)
    ap.add_argument("--thq", type=float, default=1.0)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.chemical, a.conc, a.soil, a.target_risk, a.thq), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

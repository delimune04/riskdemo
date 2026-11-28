"""Small example chemical table. Check every value against the current EPA
IRIS / RSL chemical-specific parameter table before using it for anything real.

rfd: oral reference dose, mg/kg-day; sf: oral slope factor, (mg/kg-day)^-1;
koc: L/kg; henry: dimensionless Henry's law constant (H').
"""

CHEMICALS = {
    "nitrate": {"rfd": 1.6, "sf": None, "koc": 0.0, "henry": 0.0, "source": "IRIS oral RfD (as nitrate-nitrogen)"},
    "benzene": {"rfd": 4e-3, "sf": 5.5e-2, "koc": 146.0, "henry": 0.227, "source": "IRIS RfD and upper-bound oral slope factor; Koc and H' as used in EPA RSL tables"},
}

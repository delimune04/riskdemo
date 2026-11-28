import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from riskdemo import ExposureParams, SoilColumn, cancer_risk, hazard_quotient, leaching_factor, screening_level_cancer, screening_level_noncancer, soil_screening_level  # noqa: E402
from riskdemo.leaching import dilution_factor, mixing_zone_thickness  # noqa: E402


class ExposureTests(unittest.TestCase):
    def test_nitrate_noncancer_level_matches_hand_calculation(self):
        # 1.6 mg/kg-d x 15 kg x 365 d / (350 d x 0.78 L/d) = 32.09 mg/L
        level = screening_level_noncancer(1.6)
        self.assertAlmostEqual(level, 1.6 * 15 * 365 / (350 * 0.78), places=10)
        self.assertEqual(round(level, 1), 32.1)

    def test_hq_is_one_at_screening_level(self):
        level = screening_level_noncancer(4e-3)
        self.assertAlmostEqual(hazard_quotient(level, 4e-3), 1.0, places=12)

    def test_cancer_risk_hits_target_at_screening_level(self):
        level = screening_level_cancer(5.5e-2, 1e-6)
        self.assertAlmostEqual(cancer_risk(level, 5.5e-2), 1e-6, places=18)

    def test_age_adjusted_intake_factor(self):
        p = ExposureParams()
        self.assertAlmostEqual(p.age_adjusted_ifw, 350 * (6 * 0.78 / 15 + 20 * 2.5 / 80))

    def test_risk_is_linear_in_concentration(self):
        self.assertAlmostEqual(cancer_risk(0.02, 0.055) / cancer_risk(0.01, 0.055), 2.0)

    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            hazard_quotient(-1, 1)
        with self.assertRaises(ValueError):
            ExposureParams(ef=400)


class LeachingTests(unittest.TestCase):
    def test_mixing_zone_capped_by_aquifer_thickness(self):
        c = SoilColumn(aquifer_thickness_cm=50)
        self.assertEqual(mixing_zone_thickness(c), 50)

    def test_dilution_factor_formula(self):
        c = SoilColumn()
        d = mixing_zone_thickness(c)
        self.assertAlmostEqual(dilution_factor(c), 1 + 2500 * d / (30 * 1500))
        self.assertGreater(dilution_factor(c), 1)

    def test_partition_with_no_sorption_no_volatilisation(self):
        c = SoilColumn(f_oc=0.0)
        lf = leaching_factor(c, koc=0, henry=0)
        self.assertAlmostEqual(lf, (1.7 / 0.12) / dilution_factor(c))

    def test_sorbing_chemical_leaches_less(self):
        c = SoilColumn()
        self.assertLess(leaching_factor(c, 1000, 0.2), leaching_factor(c, 10, 0.2))

    def test_soil_attenuation_reduces_leaching(self):
        base = SoilColumn()
        sam = SoilColumn(l1_cm=100, l2_cm=400)
        self.assertAlmostEqual(leaching_factor(sam, 146, 0.227), 0.25 * leaching_factor(base, 146, 0.227))

    def test_soil_level_round_trip(self):
        c = SoilColumn()
        s = soil_screening_level(0.005, c, 146, 0.227)
        self.assertTrue(math.isclose(s * leaching_factor(c, 146, 0.227), 0.005))


if __name__ == "__main__":
    unittest.main()

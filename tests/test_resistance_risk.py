import unittest

from models.resistance_risk import (
    calculate_antibiotic_resistance_rate,
    calculate_global_resistance_rate,
    calculate_organism_resistance_rate,
    calculate_pair_resistance_rate,
    estimate_resistance_risk,
    load_training_data,
)


class ResistanceRiskTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dataframe = load_training_data()

    def test_dataset_has_records(self):
        self.assertGreater(
            len(self.dataframe),
            0,
        )

    def test_global_rate_is_valid(self):
        rate = calculate_global_resistance_rate(
            self.dataframe
        )

        self.assertGreaterEqual(rate, 0.0)
        self.assertLessEqual(rate, 1.0)

    def test_organism_rate_is_valid(self):
        organism = self.dataframe.iloc[0]["organism"]

        rate = calculate_organism_resistance_rate(
            self.dataframe,
            organism,
        )

        self.assertIsNotNone(rate)
        self.assertGreaterEqual(rate, 0.0)
        self.assertLessEqual(rate, 1.0)

    def test_antibiotic_rate_is_valid(self):
        antibiotic = self.dataframe.iloc[0]["antibiotic"]

        rate = calculate_antibiotic_resistance_rate(
            self.dataframe,
            antibiotic,
        )

        self.assertIsNotNone(rate)
        self.assertGreaterEqual(rate, 0.0)
        self.assertLessEqual(rate, 1.0)

    def test_pair_rate_is_valid(self):
        organism = self.dataframe.iloc[0]["organism"]
        antibiotic = self.dataframe.iloc[0]["antibiotic"]

        rate = calculate_pair_resistance_rate(
            self.dataframe,
            organism,
            antibiotic,
        )

        self.assertIsNotNone(rate)
        self.assertGreaterEqual(rate, 0.0)
        self.assertLessEqual(rate, 1.0)

    def test_prediction_has_required_fields(self):
        organism = self.dataframe.iloc[0]["organism"]
        antibiotic = self.dataframe.iloc[0]["antibiotic"]

        result = estimate_resistance_risk(
            organism=organism,
            antibiotic=antibiotic,
        )

        self.assertIn("risk_score", result)
        self.assertIn("risk_percent", result)
        self.assertIn("risk_level", result)
        self.assertIn("confidence", result)
        self.assertIn("reasons", result)

    def test_prediction_score_is_valid(self):
        organism = self.dataframe.iloc[0]["organism"]
        antibiotic = self.dataframe.iloc[0]["antibiotic"]

        result = estimate_resistance_risk(
            organism=organism,
            antibiotic=antibiotic,
        )

        self.assertGreaterEqual(
            result["risk_score"],
            0.0,
        )

        self.assertLessEqual(
            result["risk_score"],
            1.0,
        )

    def test_risk_factors_increase_score(self):
        organism = self.dataframe.iloc[0]["organism"]
        antibiotic = self.dataframe.iloc[0]["antibiotic"]

        normal_result = estimate_resistance_risk(
            organism=organism,
            antibiotic=antibiotic,
            recent_antibiotic_exposure=False,
            previous_resistant_isolate=False,
        )

        elevated_result = estimate_resistance_risk(
            organism=organism,
            antibiotic=antibiotic,
            recent_antibiotic_exposure=True,
            previous_resistant_isolate=True,
        )

        self.assertGreaterEqual(
            elevated_result["risk_score"],
            normal_result["risk_score"],
        )


if __name__ == "__main__":
    unittest.main()
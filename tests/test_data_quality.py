import unittest

import pandas as pd

from services.data_quality import (
    validate_laboratory_data,
    validate_laboratory_csv,
)


class DataQualityTests(unittest.TestCase):

    def test_real_dataset_is_valid(self):
        result = validate_laboratory_csv()

        self.assertTrue(result["valid"])
        self.assertGreater(result["row_count"], 0)
        self.assertGreaterEqual(
            result["resistance_rate"],
            0.0,
        )
        self.assertLessEqual(
            result["resistance_rate"],
            1.0,
        )

    def test_missing_column_is_rejected(self):
        dataframe = pd.DataFrame(
            {
                "organism": ["E. coli"],
                "antibiotic": ["Ceftriaxone"],
            }
        )

        with self.assertRaises(ValueError):
            validate_laboratory_data(dataframe)

    def test_empty_dataset_is_rejected(self):
        dataframe = pd.DataFrame(
            columns=[
                "organism",
                "antibiotic",
                "susceptibility",
            ]
        )

        with self.assertRaises(ValueError):
            validate_laboratory_data(dataframe)

    def test_invalid_susceptibility_is_rejected(self):
        dataframe = pd.DataFrame(
            {
                "organism": ["E. coli"],
                "antibiotic": ["Ceftriaxone"],
                "susceptibility": ["INVALID"],
            }
        )

        with self.assertRaises(ValueError):
            validate_laboratory_data(dataframe)

    def test_missing_organism_is_rejected(self):
        dataframe = pd.DataFrame(
            {
                "organism": [None],
                "antibiotic": ["Ceftriaxone"],
                "susceptibility": ["R"],
            }
        )

        with self.assertRaises(ValueError):
            validate_laboratory_data(dataframe)

    def test_missing_antibiotic_is_rejected(self):
        dataframe = pd.DataFrame(
            {
                "organism": ["E. coli"],
                "antibiotic": [None],
                "susceptibility": ["R"],
            }
        )

        with self.assertRaises(ValueError):
            validate_laboratory_data(dataframe)

    def test_duplicate_records_are_counted(self):
        dataframe = pd.DataFrame(
            {
                "organism": [
                    "E. coli",
                    "E. coli",
                ],
                "antibiotic": [
                    "Ceftriaxone",
                    "Ceftriaxone",
                ],
                "susceptibility": [
                    "R",
                    "R",
                ],
            }
        )

        result = validate_laboratory_data(dataframe)

        self.assertTrue(result["valid"])
        self.assertEqual(
            result["duplicate_count"],
            1,
        )

    def test_lowercase_susceptibility_is_normalized(self):
        dataframe = pd.DataFrame(
            {
                "organism": ["E. coli"],
                "antibiotic": ["Ceftriaxone"],
                "susceptibility": ["r"],
            }
        )

        result = validate_laboratory_data(dataframe)

        self.assertTrue(result["valid"])
        self.assertEqual(
            result["resistant_count"],
            1,
        )


if __name__ == "__main__":
    unittest.main()
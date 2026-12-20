import unittest

from services.app_logging import (
    LOG_FILE,
    get_logger,
    log_event,
)


class TaskSixHardeningTests(unittest.TestCase):

    def test_logger_is_created(self):
        logger = get_logger(
            "task6_test_logger"
        )

        self.assertIsNotNone(logger)
        self.assertEqual(
            logger.name,
            "task6_test_logger",
        )

    def test_log_file_path_exists_after_logging(self):
        log_event(
            "unit_test_event",
            details={
                "component": "tests",
            },
        )

        self.assertTrue(LOG_FILE.exists())

    def test_log_file_does_not_contain_patient_identifier(self):
        log_event(
            "safe_event",
            details={
                "component": "tests",
                "record_count": 1,
            },
        )

        log_text = LOG_FILE.read_text(
            encoding="utf-8"
        )

        self.assertNotIn(
            "patient_name",
            log_text.lower(),
        )

        self.assertNotIn(
            "patient_id",
            log_text.lower(),
        )


if __name__ == "__main__":
    unittest.main()
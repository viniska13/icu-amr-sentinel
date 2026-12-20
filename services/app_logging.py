import logging
from pathlib import Path


PROJECT_FOLDER = Path(__file__).resolve().parents[1]
LOG_FOLDER = PROJECT_FOLDER / "logs"
LOG_FILE = LOG_FOLDER / "application.log"


def get_logger(name="icu_amr_sentinel"):
    LOG_FOLDER.mkdir(
        parents=True,
        exist_ok=True,
    )

    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )

        file_handler = logging.FileHandler(
            LOG_FILE,
            encoding="utf-8",
        )

        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        logger.propagate = False

    return logger


def log_event(
    event,
    *,
    status="INFO",
    details=None,
):
    logger = get_logger()

    safe_details = details or {}

    logger.log(
        getattr(
            logging,
            status.upper(),
            logging.INFO,
        ),
        "%s | %s",
        event,
        safe_details,
    )
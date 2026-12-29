import logging
from .settings import ENVIRONMENT

def setup_logging():

    log_level = (
        logging.DEBUG
        if ENVIRONMENT == "development"
        else logging.INFO
    )

    logging.basicConfig(
        level=log_level,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
        handlers=[
            logging.FileHandler(
                "projects/business_automation/agent.log",
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ]
    )
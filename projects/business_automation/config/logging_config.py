import logging
from .settings import ENVIRONMENT


class ContextLoggerAdapter(logging.LoggerAdapter):
    def process(self, msg, kwargs):
        request_id = self.extra.get("request_id", "-")
        job_id = self.extra.get("job_id", "-")

        msg = (
            f"[request_id={request_id}] "
            f"[job_id={job_id}] "
            f"{msg}"
        )

        return msg, kwargs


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
    # Reduce noisy third-party logs and prevent request payloads
    # from being written to application logs.
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


def get_context_logger(
    name: str,
    request_id: str = "-",
    job_id: str = "-"
):
    logger = logging.getLogger(name)

    return ContextLoggerAdapter(
        logger,
        {
            "request_id": request_id,
            "job_id": job_id
        }
    )

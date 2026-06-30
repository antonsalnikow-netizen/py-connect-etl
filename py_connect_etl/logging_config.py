import logging
from pathlib import Path


def configure_logging() -> None:
    Path("logs").mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                "logs/py_connect_etl.log",
                mode="a",
                encoding="utf-8",
            ),
        ],
    )
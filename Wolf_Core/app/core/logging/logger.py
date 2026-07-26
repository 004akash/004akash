"""
Wolf Platform
Wolf Core

Module: Logging Service

Description:
Centralized logging service used by all Wolf Platform applications.

Author:
ASHK Aerospace Technologies
"""

import logging
from pathlib import Path


class LoggerFactory:
    """
    Creates and manages application loggers.
    """

    LOG_DIRECTORY = Path("logs")

    @classmethod
    def create_logger(cls, name: str) -> logging.Logger:
        """
        Create and return a configured logger.

        Parameters
        ----------
        name : str
            Name of the logger.

        Returns
        -------
        logging.Logger
            Configured logger instance.
        """

        cls.LOG_DIRECTORY.mkdir(exist_ok=True)

        logger = logging.getLogger(name)

        if logger.handlers:
            return logger

        logger.setLevel(logging.INFO)

        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        file_handler = logging.FileHandler(
            cls.LOG_DIRECTORY / f"{name}.log",
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

        logger.propagate = False

        return logger
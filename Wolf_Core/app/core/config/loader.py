"""
Wolf Platform
Wolf Core

Module: Configuration Loader

Description:
Loads application configuration.
"""

from app.core.config.settings import (
    SystemSettings,
    LoggingSettings,
    DatabaseSettings,
)


class ConfigLoader:
    """
    Loads all Wolf Platform configuration.
    """

    @staticmethod
    def load_system() -> SystemSettings:

        return SystemSettings(
            name="Wolf Platform",
            version="1.0.0",
            environment="development",
        )

    @staticmethod
    def load_logging() -> LoggingSettings:

        return LoggingSettings(
            level="INFO",
            directory="logs",
        )

    @staticmethod
    def load_database() -> DatabaseSettings:

        return DatabaseSettings(
            host="localhost",
            port=5432,
            database="Wolf",
            username="Wolf",
            password="Wolf",
        )
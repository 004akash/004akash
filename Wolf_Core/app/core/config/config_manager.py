"""
Wolf Platform
Wolf Core

Module: Configuration Manager

Description:
Provides centralized access to application configuration.
"""

from app.core.config.loader import ConfigLoader


class ConfigManager:
    """
    Central configuration manager.

    Loads configuration once and provides
    access to the rest of the application.
    """

    def __init__(self):

        self.system = ConfigLoader.load_system()

        self.logging = ConfigLoader.load_logging()

        self.database = ConfigLoader.load_database()

    def get_system(self):

        return self.system

    def get_logging(self):

        return self.logging

    def get_database(self):

        return self.database
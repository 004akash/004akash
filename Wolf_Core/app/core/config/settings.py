"""
Wolf Platform
Wolf Core

Module: Configuration Settings

Description:
Defines the application's configuration models.
"""

from dataclasses import dataclass


@dataclass
class SystemSettings:
    """
    General system settings.
    """

    name: str
    version: str
    environment: str


@dataclass
class LoggingSettings:
    """
    Logging configuration.
    """

    level: str
    directory: str


@dataclass
class DatabaseSettings:
    """
    Database configuration.
    """

    host: str
    port: int
    database: str
    username: str
    password: str
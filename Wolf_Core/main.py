"""
Wolf Platform
Wolf Core

Main Entry Point
"""

from app.core.logging import LoggerFactory
from app.core.config import ConfigManager
from app.core.health import HealthManager
from app.core.auth import AuthenticationManager


def main():

    logger = LoggerFactory.create_logger("WolfCore")

    config = ConfigManager()
    health = HealthManager()
    auth = AuthenticationManager()

    logger.info("=" * 60)
    logger.info("Wolf Platform Starting")
    logger.info("=" * 60)

    # -------------------------
    # Configuration
    # -------------------------

    system = config.get_system()

    logger.info(f"System : {system.name}")
    logger.info(f"Version: {system.version}")
    logger.info("")

    # -------------------------
    # Health
    # -------------------------

    logger.info("Health Checks")

    for check in health.run_checks():

        logger.info(
            f"{check.component:<20} {check.status:<10}"
        )

    logger.info("")

    # -------------------------
    # Authentication
    # -------------------------

    logger.info("Authentication Test")

    user = auth.authenticate("admin", "admin123")

    if user:

        logger.info("Login Successful")

        logger.info(f"Username : {user.username}")

        logger.info(f"Role     : {user.role.value}")

    else:

        logger.error("Login Failed")

    logger.info("=" * 60)


if __name__ == "__main__":
    main()
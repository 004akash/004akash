"""Development entry point for Guardian Platform."""

import logging

from guardian_platform.core.platform import GuardianCore


def main() -> None:
    """Start and report the local platform foundation status."""
    core = GuardianCore.from_default_config()
    logging.getLogger(__name__).info("%s started", core.settings.application_name)
    print(core.health.get_status().to_dict())


if __name__ == "__main__":
    main()

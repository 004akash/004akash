"""Static safe startup banner for command-line and log presentation."""

PLATFORM_BANNER = """Guardian Platform Launcher
Service lifecycle controller — dependency-aware, fail-closed startup."""


def render_banner() -> str:
    """Return the presentation-only launcher banner without environment details."""
    return PLATFORM_BANNER

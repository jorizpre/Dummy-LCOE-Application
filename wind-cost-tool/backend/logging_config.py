"""Logging configuration for the backend application."""

import logging
import sys


def setup_logging(level: str = "INFO") -> None:
    """Configure logging for the backend application."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

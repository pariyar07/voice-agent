"""Structured logging configuration."""

import logging
import sys
from typing import Any

try:
    import structlog

    STRUCTLOG_AVAILABLE = True
except ImportError:
    STRUCTLOG_AVAILABLE = False


def setup_logging(
    level: str = "INFO",
    json_format: bool = False,
    service_name: str = "ai-therapist",
) -> None:
    """
    Configure application logging.

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR)
        json_format: If True, output logs as JSON (for production)
        service_name: Service name to include in logs
    """
    log_level = getattr(logging, level.upper(), logging.INFO)

    if STRUCTLOG_AVAILABLE and json_format:
        _setup_structlog(log_level, service_name)
    else:
        _setup_standard_logging(log_level, service_name)


def _setup_standard_logging(level: int, service_name: str) -> None:
    """Configure standard Python logging."""
    format_string = f"%(asctime)s - {service_name} - %(name)s - %(levelname)s - %(message)s"

    logging.basicConfig(
        level=level,
        format=format_string,
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    # Reduce noise from third-party libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("websockets").setLevel(logging.WARNING)


def _setup_structlog(level: int, service_name: str) -> None:
    """Configure structlog for structured JSON logging."""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.dev.set_exc_info,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> Any:
    """
    Get a logger instance.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Logger instance (structlog if available, else standard logging)
    """
    if STRUCTLOG_AVAILABLE:
        return structlog.get_logger(name)
    return logging.getLogger(name)


class SessionLogger:
    """
    Context-aware logger for therapy sessions.

    Automatically includes session ID and channel in all log messages.
    """

    def __init__(self, session_id: str, channel: str):
        """
        Initialize session logger.

        Args:
            session_id: Session identifier
            channel: Communication channel (livekit, twilio)
        """
        self.session_id = session_id
        self.channel = channel
        self._logger = get_logger("session")

    def _with_context(self, **kwargs) -> dict[str, Any]:
        """Add session context to log data."""
        return {
            "session_id": self.session_id,
            "channel": self.channel,
            **kwargs,
        }

    def info(self, message: str, **kwargs) -> None:
        """Log info message with session context."""
        if STRUCTLOG_AVAILABLE:
            self._logger.info(message, **self._with_context(**kwargs))
        else:
            self._logger.info(f"[{self.session_id}] {message}")

    def warning(self, message: str, **kwargs) -> None:
        """Log warning message with session context."""
        if STRUCTLOG_AVAILABLE:
            self._logger.warning(message, **self._with_context(**kwargs))
        else:
            self._logger.warning(f"[{self.session_id}] {message}")

    def error(self, message: str, **kwargs) -> None:
        """Log error message with session context."""
        if STRUCTLOG_AVAILABLE:
            self._logger.error(message, **self._with_context(**kwargs))
        else:
            self._logger.error(f"[{self.session_id}] {message}")

    def debug(self, message: str, **kwargs) -> None:
        """Log debug message with session context."""
        if STRUCTLOG_AVAILABLE:
            self._logger.debug(message, **self._with_context(**kwargs))
        else:
            self._logger.debug(f"[{self.session_id}] {message}")

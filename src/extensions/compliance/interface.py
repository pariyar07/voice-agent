"""Compliance service interface for V2 audit logging and HIPAA."""

from abc import ABC, abstractmethod
from typing import Any, Literal
from datetime import datetime


class ComplianceService(ABC):
    """
    Abstract interface for compliance and audit logging.

    V2 Implementation will provide:
    - HIPAA-compliant audit logging
    - Data access tracking
    - Consent management
    - Data retention policies
    - PHI (Protected Health Information) handling
    """

    @abstractmethod
    async def log_access(
        self,
        user_id: str,
        resource_type: str,
        action: Literal["read", "write", "delete"],
        resource_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Log a data access event for audit trail.

        Args:
            user_id: User performing the action
            resource_type: Type of resource accessed (session, profile, etc.)
            action: Action performed
            resource_id: Specific resource identifier
            metadata: Additional audit metadata
        """
        pass

    @abstractmethod
    async def log_consent(
        self,
        user_id: str,
        consent_type: str,
        granted: bool,
        ip_address: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Log a consent decision for compliance.

        Args:
            user_id: User giving/revoking consent
            consent_type: Type of consent (data_storage, analytics, etc.)
            granted: Whether consent was granted or revoked
            ip_address: User's IP address
            metadata: Additional consent metadata
        """
        pass

    @abstractmethod
    async def check_consent(
        self,
        user_id: str,
        consent_type: str,
    ) -> bool:
        """
        Check if user has granted a specific consent.

        Args:
            user_id: User to check
            consent_type: Type of consent to verify

        Returns:
            True if consent is active, False otherwise
        """
        pass

    @abstractmethod
    async def get_audit_log(
        self,
        user_id: str | None = None,
        since: datetime | None = None,
        until: datetime | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """
        Retrieve audit log entries.

        Args:
            user_id: Filter by user (None for all)
            since: Start date filter
            until: End date filter
            limit: Maximum entries to return

        Returns:
            List of audit log entries
        """
        pass

    @abstractmethod
    async def request_data_deletion(
        self,
        user_id: str,
        reason: str,
    ) -> str:
        """
        Request deletion of all user data (GDPR/CCPA).

        Args:
            user_id: User requesting deletion
            reason: Reason for deletion request

        Returns:
            Request ID for tracking
        """
        pass


class NoOpComplianceService(ComplianceService):
    """
    No-op compliance service for V1.

    All compliance operations are silently ignored.
    Replace with a real implementation for HIPAA compliance in V2.
    """

    async def log_access(
        self,
        user_id: str,
        resource_type: str,
        action: Literal["read", "write", "delete"],
        resource_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """No-op: access not logged."""
        pass

    async def log_consent(
        self,
        user_id: str,
        consent_type: str,
        granted: bool,
        ip_address: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """No-op: consent not logged."""
        pass

    async def check_consent(
        self,
        user_id: str,
        consent_type: str,
    ) -> bool:
        """No-op: assume consent granted."""
        return True

    async def get_audit_log(
        self,
        user_id: str | None = None,
        since: datetime | None = None,
        until: datetime | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """No-op: no audit log available."""
        return []

    async def request_data_deletion(
        self,
        user_id: str,
        reason: str,
    ) -> str:
        """No-op: returns dummy request ID."""
        return "noop-deletion-request"

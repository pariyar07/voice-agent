"""Compliance service for audit logging and HIPAA readiness."""

from .interface import ComplianceService, NoOpComplianceService

__all__ = ["ComplianceService", "NoOpComplianceService"]

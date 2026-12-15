"""Provider abstraction for subscription provisioning.

Real providers integrate behind this adapter; FakeProvider is used for the MVP.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID


@dataclass
class ProvisionResult:
    """Result of a provider provisioning call."""

    success: bool
    provider_reference: str | None = None
    message: str = ""


class Provider(ABC):
    """Abstract provider interface."""

    @abstractmethod
    def provision(self, plan_id: UUID, server_id: UUID, idempotency_key: str, duration_days: int) -> ProvisionResult: ...

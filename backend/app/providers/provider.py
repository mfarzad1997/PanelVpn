from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID


@dataclass
class ProvisionResult:
    success: bool
    provider_reference: str | None = None
    message: str = ""


class Provider(ABC):
    @abstractmethod
    def provision(self, plan_id: UUID, server_id: UUID, idempotency_key: str, duration_days: int) -> ProvisionResult: ...

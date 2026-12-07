import uuid

from app.providers.provider import Provider, ProvisionResult


class FakeProvider(Provider):
    """Simulated provider for local MVP provisioning."""

    def __init__(self) -> None:
        self.fail_next = False

    def provision(self, plan_id, server_id, idempotency_key: str, duration_days: int) -> ProvisionResult:
        if self.fail_next:
            self.fail_next = False
            return ProvisionResult(success=False, message="Simulated provisioning failure")
        return ProvisionResult(success=True, provider_reference=f"fake-sub-{uuid.uuid4()}")

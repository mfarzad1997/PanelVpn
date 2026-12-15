"""Simulated provider for local MVP provisioning.

Clearly labelled as test data; supports success and failure simulation.
"""

import uuid

from app.providers.provider import Provider, ProvisionResult


class FakeProvider(Provider):
    """Fake VPN provider that simulates provisioning outcomes."""

    def __init__(self) -> None:
        self.fail_next = False

    def provision(self, plan_id, server_id, idempotency_key: str, duration_days: int) -> ProvisionResult:
        """Simulate provisioning. If ``fail_next`` is set, fail once then recover."""
        if self.fail_next:
            self.fail_next = False
            return ProvisionResult(success=False, message="Simulated provisioning failure")
        return ProvisionResult(success=True, provider_reference=f"fake-sub-{uuid.uuid4()}")

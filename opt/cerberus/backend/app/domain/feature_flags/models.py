from dataclasses import dataclass


@dataclass(frozen=True)
class FeatureFlag:
    key: str
    tenant_id: str
    enabled: bool

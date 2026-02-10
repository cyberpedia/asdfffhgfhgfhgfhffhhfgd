from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass
class HardwareReservation:
    reservation_id: str
    equipment_id: str
    user_id: str
    start_at: datetime
    end_at: datetime
    idle_timeout_minutes: int = 15
    voltage_limit_v: float = 5.0
    current_limit_ma: int = 500


class HardwareLabManager:
    def __init__(self) -> None:
        self.reservations: list[HardwareReservation] = []

    def reserve(self, equipment_id: str, user_id: str, start_at: datetime | None = None) -> HardwareReservation:
        if start_at is None:
            start_at = datetime.now(UTC)
        end_at = start_at + timedelta(hours=2)

        for reservation in self.reservations:
            if reservation.equipment_id != equipment_id:
                continue
            if not (end_at <= reservation.start_at or start_at >= reservation.end_at):
                raise PermissionError("EQUIPMENT_SLOT_CONFLICT")

        booking = HardwareReservation(
            reservation_id=str(uuid.uuid4()),
            equipment_id=equipment_id,
            user_id=user_id,
            start_at=start_at,
            end_at=end_at,
        )
        self.reservations.append(booking)
        return booking

    def reset_equipment(self, equipment_id: str) -> dict[str, str]:
        return {
            "equipment_id": equipment_id,
            "firmware": "reflashed",
            "eeprom": "cleared",
            "watchdog": "armed",
        }

    def emergency_stop(self, equipment_id: str) -> dict[str, str]:
        return {
            "equipment_id": equipment_id,
            "relay": "power_cut",
            "reason": "e-stop invoked",
        }

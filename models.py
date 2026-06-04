import uuid
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Alarm:
    """
    Domain model representing an alarm.
    Uses UUID for unique identification, and keeps track of its trigger status
    to prevent duplicate alerting if the system drifts or wakes from sleep.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    trigger_time: datetime = field(default_factory=datetime.now)
    label: str = "Alarm"
    is_triggered: bool = False

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class CallerState(BaseModel):
    caller_number: str = ""
    trunk_number: str = ""
    customer_name: Optional[str] = None
    plate_number: Optional[str] = None
    vehicle_info: Optional[str] = None
    service_type: Optional[str] = None
    preferred_date: Optional[str] = None
    urgency_level: str = "NORMAL"
    notes: List[str] = Field(default_factory=list)
    collected_slots: Dict[str, Any] = Field(default_factory=dict)

    def summary_line(self) -> str:
        facts = []
        if self.customer_name:
            facts.append(f"Namn: {self.customer_name}")
        if self.plate_number:
            facts.append(f"Regnr: {self.plate_number}")
        if self.vehicle_info:
            facts.append(f"Fordon: {self.vehicle_info}")
        if self.service_type:
            facts.append(f"Ärende: {self.service_type}")
        return " | ".join(facts) if facts else "Ingen kunddata insamlad än."
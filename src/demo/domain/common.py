from datetime import datetime
from dataclasses import dataclass


@dataclass
class Event:
    occurred_at: datetime

class ValueObject:
    ...

class Entity:
    ...

@dataclass
class AggregateRoot(Entity):
    events: list[Event]

    def add_event(self, event: Event):
        self.events.append(event)

    def clear_events(self):
        self.events.clear()

    def get_events(self) -> list[Event]:
        return self.events
from demo.domain.common import Event


class EventHandler:
    def handle(self, event: Event):
        ...

class EventsBus:
    def __init__(self):
        self.handlers: dict[type[Event], EventHandler] = {}

    def register_handler(self, event: type[Event], handler: EventHandler):
        self.handlers[event] = handler
    
    def publish(self, event: Event):
        # WAŻNE: event to instance (np. ProductUpdatedEvent(...))
        # ale handlers dict ma klucze to types (ProductUpdatedEvent class)
        # Musimy sprawdzić type(event) not event
        event_type = type(event)
        if event_type in self.handlers:
            handler = self.handlers[event_type]
            handler.handle(event)
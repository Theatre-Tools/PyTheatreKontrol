from typing import TYPE_CHECKING, Any, Callable

from .callHandler import CallHandler

if TYPE_CHECKING:
    from . import Serial

"""
The serial dispatcher is a much simpler implementation of the PyOSC dispatcher.
They both do fundamentally the same thing, point messages coming in to the correct Callables.

"""


class Handler:
    def __init__(self, identifier: str, match: bytes, callback: Callable):
        self.idntifier: str = identifier
        self.match: bytes = match
        self.callback: Callable[[Any], None] = callback
        self.enabled: bool = True
        self._unregister_action: Callable
        self._pause_action: Callable
        self._unpause_action: Callable

    def _bind_controls(self, Unregiter: Callable, Pause: Callable, Unpause: Callable):
        self._unregister_action = Unregiter
        self._pause_action = Pause
        self._unpause_action = Unpause

    def pause(self):
        self._pause_action()

    def unpause(self):
        self._unpause_action()

    def drop(self):
        self._unregister_action()

    def unregister(self):
        self._unregister_action()

    def run(self, data):
        self.callback(data)


class SerialDispatcher:
    def __init__(self, transport: Serial):
        self.transport = transport
        self.handlers = []
        self.pending = []
        self.call_handler = CallHandler(self)

    def register(self, identifier: str, match: bytes, callback: Callable) -> Handler:
        handler = Handler(identifier, match, callback)

        def unregister() -> None:
            if handler in self.handlers:
                self.handlers.remove(handler)

        def pause() -> None:
            handler.enabled = False

        def unpause() -> None:
            handler.enabled = True

        self.handlers.append(handler)
        handler._bind_controls(unregister, pause, unpause)
        return handler

    def deregister(self, event: str):
        self.handlers.remove(event)

    def pause(self, event: str):
        handlers = [d.get(event, None) for d in self.handlers]
        if handlers.__len__() > 0:
            for e in handlers:
                e.enabled = False

    def unpause(self, event: str):
        handlers = [d.get(event, None) for d in self.handlers]
        if handlers.__len__() > 0:
            for e in handlers:
                e.enabled = True

    def dispatch(self, data: bytes):
        for handler in self.handlers:
            if not handler.enabled:
                continue
            if handler.match in data:
                handler.run(data)

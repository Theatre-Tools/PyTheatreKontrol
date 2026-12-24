import queue
import threading


class CallHandler:
    def __init__(self, dispatcher):
        self.dispatcher = dispatcher
        self.queue_lock = threading.Lock()
        self.transport = dispatcher.transport
        self.queues: dict[str, queue.Queue[bytes]] = {}

    def call(self, identifier: str, send_bytes: bytes, recv_prefix: bytes) -> bytes:
        responses: queue.Queue[bytes] = queue.Queue()

        with self.queue_lock:
            if identifier in self.queues:
                raise RuntimeError(f"A call with identifier {identifier} is already pending")

            handler = self.dispatcher.register(identifier, recv_prefix, responses.put)
            self.queues[identifier] = responses

        try:
            self.transport.send(send_bytes)
            return responses.get(timeout=5)

        except queue.Empty:
            raise TimeoutError(f"Timed out waiting for response to {identifier}")

        finally:
            with self.queue_lock:
                self.queues.pop(identifier, None)
                handler.drop()

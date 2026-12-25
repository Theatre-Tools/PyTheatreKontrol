import queue
import threading
import time


class CallHandler:
    def __init__(self, dispatcher):
        self.dispatcher = dispatcher
        self.queue_lock = threading.Lock()
        self.transport = dispatcher.transport
        self.queues: dict[str, queue.Queue[bytes]] = {}

    def call(
        self,
        identifier: str,
        send_bytes: bytes,
        recv_prefix: bytes,
        max_responses: int = 1,
        timeout: float = 5.0,
    ) -> list[bytes] | bytes:
        if max_responses < 1:
            raise ValueError("max_responses must be at least 1")

        responses: queue.Queue[bytes] = queue.Queue()

        with self.queue_lock:
            if identifier in self.queues:
                raise RuntimeError(f"A call with identifier {identifier} is already pending")

            handler = self.dispatcher.register(identifier, recv_prefix, responses.put)
            self.queues[identifier] = responses

        collected: list[bytes] = []
        deadline = time.monotonic() + timeout

        try:
            self.transport.send(send_bytes)

            while len(collected) < max_responses:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise queue.Empty

                collected.append(responses.get(timeout=remaining))

            return collected

        except queue.Empty:
            raise TimeoutError(f"Timed out waiting for response to {identifier} (got {len(collected)}/{max_responses})")

        finally:
            with self.queue_lock:
                self.queues.pop(identifier, None)
                handler.drop()

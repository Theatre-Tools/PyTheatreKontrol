import threading
from abc import ABC, abstractmethod
from contextlib import contextmanager
from select import select
from socket import AF_INET, SOCK_STREAM, socket
from typing import Callable

import serial

from ...core.exceptions import SerialIOError, SerialNotConnectedError, SerialTransportError
from .dispatcher import SerialDispatcher


class Serial(ABC):
    """A protocol for Serial transport classes."""

    def __init__(self, auto_connect: bool = True) -> None:
        self.auto_connect = auto_connect
        self._io_lock = threading.RLock()
        self.receiver: Callable[[bytes], None] | None = None
        self.background: threading.Thread | None = None
        self.stop_flag = threading.Event()
        self.dispatcher = SerialDispatcher(self)

    def __enter__(self) -> "Serial":
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        try:
            self.disconnect()
        except SerialNotConnectedError:
            pass

    @property
    @contextmanager
    def conn(self):
        """Thread safe method to write and read from a serial connection without closing on exit"""
        with self._io_lock:
            if not self.is_connected():  # type: ignore
                if self.auto_connect:
                    self.connect()
                else:
                    raise SerialNotConnectedError("Serial connection not active and auto_connect is disabled.")
            try:
                yield self
            except SerialIOError:
                try:
                    self.disconnect()
                except SerialTransportError:
                    pass
                raise

    @abstractmethod
    def connect(self) -> None:
        """Connect to the serial device."""
        ...

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from the serial device."""
        ...

    @abstractmethod
    def send(self, data: bytes) -> None:
        """Send data to the serial device."""
        ...

    @abstractmethod
    def set_receive_callback(self, receiver: Callable[[bytes], None]) -> None:
        """Set a callback function to be called when data is received."""
        ...


class SerialRS232(Serial):
    """A Class for Serial transport over RS232."""

    def __init__(self, device: str = "/dev/ttyUSB0", baud_rate: int = 115200):
        self.device = device
        self.baud_rate = baud_rate
        self.receiver: Callable[[bytes], None] | None = None
        self.background: threading.Thread | None = None
        self.stop_flag = threading.Event()
        self.dispatcher = SerialDispatcher(self)
        self.connection: serial.Serial | None = None

    @property
    def is_connected(self) -> bool:
        return self.connection is not None

    def connect(self):
        """Connect to the serial device over RS232."""
        self.connection = serial.Serial(
            port=self.device,
            baudrate=self.baud_rate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=0.05,  # Short timeout so the background thread checks stop_flag frequently
        )
        self.stop_flag.clear()
        self.set_receive_callback(self.dispatcher.dispatch)
        self.background = threading.Thread(target=self._receive_data, daemon=True)
        self.background.start()

    def disconnect(self):
        """Disconnect from the serial device over RS232."""
        if self.connection and self.background:
            self.stop_flag.set()
            self.background.join()
            self.connection.close()
            self.connection = None
            self.background = None
        else:
            raise RuntimeError("Not connected to the serial device.")

    def send(self, data: bytes):
        if self.connection and self.background:
            self.connection.write(data)
        else:
            raise RuntimeError("No serial connection")

    def set_receive_callback(self, receiver: Callable[[bytes], None]) -> None:
        self.receiver = receiver

    def _receive_data(self) -> None:
        while not self.stop_flag.is_set() and self.connection and self.connection.is_open:
            try:
                bytes_waiting = self.connection.in_waiting
                data = self.connection.read(bytes_waiting or 1)
                if data and self.receiver:
                    self.receiver(data)
            except serial.SerialException:
                break


class SerialTCP(Serial):
    """A class for Serial transport over TCP."""

    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.connection: socket | None = None
        self.receiver: Callable[[bytes], None] | None = None
        self.background: threading.Thread | None = None
        self.stop_flag = threading.Event()
        self.dispatcher = SerialDispatcher(self)

    @property
    def is_connected(self) -> bool:
        return self.connection is not None

    def connect(self) -> None:
        """Connect to the serial device over TCP."""
        self.connection = socket(AF_INET, SOCK_STREAM)
        self.connection.connect((self.host, self.port))
        self.stop_flag.clear()
        self.background = threading.Thread(target=self._receive_data, daemon=True)
        self.set_receive_callback(self.dispatcher.dispatch)
        self.background.start()

    def disconnect(self) -> None:
        """Disconnect from the serial device over TCP."""
        if self.connection and self.background:
            self.stop_flag.set()
            self.connection.close()
            self.background.join()
            self.connection = None
            self.background = None
        else:
            raise RuntimeError("Not connected to the serial device.")

    def send(self, data: bytes) -> None:
        """Send data to the serial device over TCP."""
        if self.connection:
            self.connection.sendall(data)
        else:
            raise RuntimeError("Not connected to the serial device.")

    def set_receive_callback(self, receiver: Callable[[bytes], None]) -> None:
        """Set a callback function to be called when data is received over TCP."""
        self.receiver = receiver

    def _receive_data(self) -> None:
        """Background thread to receive data from the serial device over TCP."""
        while not self.stop_flag.is_set() and self.connection:
            read, _write, _exec = select([self.connection], [], [], 0.01)
            for sock in read:
                data = sock.recv(1024)
                if data and self.receiver:
                    self.receiver(data)

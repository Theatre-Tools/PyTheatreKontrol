import threading

from pytk.av.projectors.projector import Projector
from pytk.transport.serial import SerialTCP

from .driver import hDriver
from .power import ChristieHPower


class ChristieH(Projector):
    """A class representing a Christie H series projector."""

    def __init__(self, name: str, device_id: str, serial_number: str, transport: SerialTCP):
        super().__init__(name, device_id, serial_number)
        self.transport = transport
        self._driver = hDriver(self)
        self.power = ChristieHPower(self)
        self.lasterr: bytes | None = None
        self.model_name: str | None = None
        self.tempurature_unit: str = "°C"
        self.tempurature: float | None = None
        self.dhcp: bool | None = None
        self.monthread: threading.Thread | None = None

    def connect(self) -> None:
        """Connect to the Christie H series projector."""
        try:
            self.transport.connect()
            print(f"Connected to server {self.transport.host}:{self.transport.port}")
            self._driver._init_tasks()
            self.monthread = threading.Thread(target=self._driver._background_tasks())
        except Exception as e:
            raise e

    def disconnect(self) -> None:
        """Disconnect from the Christie H series projector."""
        self.transport.disconnect()

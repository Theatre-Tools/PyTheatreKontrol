import threading

from pytk.av.projectors.lens import LenseDetails
from pytk.av.projectors.projector import Projector
from pytk.av.projectors.supported_features import sourceTypes, supportedFeatures
from pytk.transport.serial import SerialTCP

from .driver import Christie_H_TestPatterns, hDriver
from .lens import ChristieHMountLens, ChristieHMountLensDriver
from .power import ChristieHPower
from .service import Christie_H_Service_commands


class ChristieH(Projector):
    """A class representing a Christie H series projector."""

    def __init__(
        self,
        name: str,
        device_id: str,
        serial_number: str,
        transport: SerialTCP,
        lens: LenseDetails,
        servive_mode_on_boot: bool = False,
    ):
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
        self.lens_details = lens
        self.lens = ChristieHMountLens(driver=ChristieHMountLensDriver(conn=self.transport), details=lens)
        self.features = supportedFeatures(
            zoom=True,
            focus=True,
            shutter=True,
            interchangeable_lens=True,
            sources=2,
            source_type=sourceTypes.UHP,
            resolution="1920x1200px",
            source_wattage=450,
            inputs=["HDMI1", "HDMI2", "SDI3G"],
            outputs=[],
            control_protocols=["Serial over IP", "RS232"],
        )
        self.service_commands = Christie_H_Service_commands(self)
        self.service_mode_on_boot = servive_mode_on_boot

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


__all__ = ["ChristieH", "Christie_H_TestPatterns"]

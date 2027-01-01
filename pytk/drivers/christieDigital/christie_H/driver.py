import re
import shlex
import time
from dataclasses import dataclass
from enum import IntEnum
from typing import TYPE_CHECKING

from pytk.av.projectors.driver import ProjectorTransportDriver
from pytk.av.projectors.projectorPower import _powerState
from pytk.av.projectors.source import sourceStatus
from pytk.core.exceptions import FeatureNotSupported
from pytk.drivers.christieDigital.christie_H.lens import LockStates
from pytk.transport.serial import Serial

if TYPE_CHECKING:
    from . import ChristieH

FRAME_RE = re.compile(r"^\(\s*([^!\s]+)!(\S+)\s+(.*)\s*\)$")


class Christie_H_TestPatterns(IntEnum):
    OFF = 0
    GRID = 1
    WHITE = 2
    BLACK = 3
    CHECKER_BOARD = 4
    COLOR_BAR = 5
    RED = 6
    GREEN = 7
    BLUE = 8
    YELLOW = 9
    MAGENTA = 10
    CYAN = 11
    BORESIGHT = 12


def encode(data) -> bytes:
    return data.encode("ASCII")


def get_lamp_hours(conn: Serial, lamp: int) -> float:
    send = f"LIF+L{lamp}H?"
    receive = f"LIF+LP{lamp}H!"
    response = conn.dispatcher.call_handler.call(f"Lamp {lamp}", encode(send), encode(receive))
    if response:
        return float(str(response).split("!")[1])
    else:
        raise Exception(f"Unexpected response {response}")


@dataclass(frozen=True, slots=True)
class StatusResponse:
    code: str  # e.g. "000" (or "SST!000" if you don't split on '!')
    parameter: str  # e.g. "DWU550-G"
    value: str | bool | float  # e.g. "Model Name"

    @classmethod
    def parse(cls, message: bytes | str) -> "StatusResponse":
        text = message.decode("utf-8", errors="replace") if isinstance(message, bytes) else str(message)
        match = FRAME_RE.match(text.strip())
        if not match:
            raise ValueError(f"Unexpected status frame: {text!r}")

        _prefix, code, rest = match.groups()
        parts = shlex.split(rest, posix=True)
        if len(parts) < 2:
            raise ValueError(f"Missing parameter/value in frame: {text!r}")

        parameter, value = parts[0], " ".join(parts[1:])
        return cls(code=code, parameter=parameter, value=value)


class hDriver(ProjectorTransportDriver):
    def __init__(self, projector: ChristieH):
        self.projector = projector
        self.conn = projector.transport

    def raise_unsupported_capability(self):
        raise FeatureNotSupported(
            f"The selected projector {self.projector.model_name}, or it's Driver do not support that feature."
        )

    def _status_updator(self, data: bytes):
        status = [StatusResponse.parse(str(message)) for message in data]
        model = next((d for d in status if d.parameter == "Model Name"), None)
        if model:
            self.projector.model_name = str(model.value)
        serial = next((d for d in status if d.parameter == "Serial Number"), None)
        if serial:
            self.projector.serial_number = str(serial.value)
        dhcp = next((d for d in status if d.parameter == "DHCP"), None)
        if dhcp:
            if dhcp.value == "true":
                self.projector.dhcp = True
            else:
                self.projector.dhcp = False
        temp = next((d for d in status if d.parameter == "System Temperature"), None)
        if temp:
            if str(temp.value).endswith("F"):
                self.projector.tempurature_unit = "°F"
            else:
                self.projector.tempurature_unit = "°C"
            self.projector.tempurature = float(str(temp.value)[:-1])
        lockstate = next((d for d in status if d.parameter == "Lens Lock Setting"), None)
        if lockstate and lockstate.value == "Allow":
            self.projector.lens.lens_motors.state = LockStates.UNLOCKED
        elif lockstate:
            self.projector.lens.lens_motors.state = LockStates.LOCKED
        else:
            self.projector.lens.lens_motors.state = LockStates.UNKNOWN

    def _init_tasks(self):
        self.conn.dispatcher.register("Status Updator Background", b"SST!", self._status_updator)
        self.conn.send(b"(SST?)")
        if self.projector.service_mode_on_boot:
            self.set_service_mode()

    def _background_tasks(self):
        """These tasks run every 5 minutes to update statistical information and other non critical system info.
        These tasks should NOT be used for Mission critical infomation, e.g. Lamp blow events, system errors etc.
        For the Christie H Series (and most Christie Model lines), you are best relying on SNMP for trap infomation.
        """

        # Get the last serial error:
        error = self.conn.dispatcher.call_handler.call("Error", b"LSE?", b"LSE!")
        if error and isinstance(error, bytes):
            self.projector.lasterr = error
        time.sleep(300)

    def poweron(self):
        """This endpoint might not work. I don't have hardware on hand right now, and while the Serial API does not mention these
        endpoints, the firmware does? If these aren't present in the H-Series, as the documentation suggests, they will be replaced
        by remote control emulation.
        """
        self.conn.send(b"(PWR 1)")

    def poweroff(self):
        """See above disclaimer."""
        self.conn.send(b"(PWR 0)")

    def cool(self):
        self.raise_unsupported_capability()

    def get_raw_power_state(self) -> _powerState:
        """
        The documentation isn't particularly forthcoming as to the exact response to this request, therfore I've kinda just guessed based on
        the documentation for similar product lines.
        """
        response = self.conn.dispatcher.call_handler.call("Get Power State", b"(PWR?)", b"PWR!")
        status = str(response).split("!")[1]
        if status == "000":
            state = _powerState.OFF
        elif status == "001":
            state = _powerState.ON
        elif status == "010":
            state = _powerState.COOLING
        elif status == "011":
            state = _powerState.HEATING
        else:
            state = _powerState.UNKNOWN
        self.projector.power.state = state
        return state

    def get_raw_source_status(self, source_number: int) -> sourceStatus:
        raise NotImplementedError

    def get_raw_lamp_hours(self, lamp: int = 1) -> int | float | None:
        response = get_lamp_hours(self.conn, lamp)
        if response:
            return response

    def set_test_patterm(self, pattern: Christie_H_TestPatterns | None = None):
        """Some test patterns, not sure which (thanks Christie) require the projector to be in service mode,
        make of that what you will.
        """
        if pattern is None:
            pattern = Christie_H_TestPatterns.OFF
        # Send command to set the pattern.
        self.conn.send(encode(f"(ITP {pattern.value})"))

    def set_service_mode(self):
        """Gives current serial session service privilages.
        WARNING: I have no idea if this will have detremental effects in the long term, the documentation does little in the way of
        explaining what it actually does.
        """
        self.conn.send(b'(UID "service,service")')

    def get_current_configuration(self) -> list[bytes] | bytes | None:
        """Returns the current configuration. REQUIRES SERVICE MODE."""
        config = self.conn.dispatcher.call_handler.call("Get current config", b"(PIF+CFVS?)", b"PIF+CFVS!")
        return config

    def set_pc_mode(self, enable: bool):
        """Enables or disables PC mode. REQUIRES SERVICE MODE."""
        if enable:
            self.conn.send(b"(PCM 1)")
        else:
            self.conn.send(b"(PCM 0)")


def get_master_status(self: hDriver | Serial) -> list[StatusResponse]:
    if isinstance(self, Serial):
        conn = self
    else:
        conn = self.conn
    status_all = conn.dispatcher.call_handler.call(
        "Status_All",
        send_bytes=b"(SST?)",
        recv_prefix=b"SST!",
        max_responses=25,
    )
    return [StatusResponse.parse(str(message)) for message in status_all]

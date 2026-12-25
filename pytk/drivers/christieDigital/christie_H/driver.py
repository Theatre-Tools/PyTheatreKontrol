from typing import TYPE_CHECKING

from pytk.av.projectors.source import sourceStatus

from ....av.projectors.driver import ProjectorTransportDriver
from ....av.projectors.projectorPower import _powerState
from ....core.exceptions import FeatureNotSupported

if TYPE_CHECKING:
    from . import ChristieH


class hDriver(ProjectorTransportDriver):
    def __init__(self, projector: ChristieH):
        self.projector = projector
        self.conn = projector.transport

    def _background_tasks(self):
        """These tasks run every 5 minutes to update statistical information and other non critical system info.
        These tasks should NOT be used for Mission critical infomation, e.g. Lamp blow events, system errors etc.
        For the Christie H Series (and most Christie Model lines), you are best relying on SNMP for trap infomation.
        """
        pass

    def poweron(self):
        self.conn.send(b"(PWR 1)")

    def poweroff(self):
        self.conn.send(b"(PWR 0)")

    def cool(self):
        raise FeatureNotSupported("That command is not supported, call poweroff for that functionality")

    def get_raw_power_state(self) -> _powerState:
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

    def get_raw_lamp_hours(self) -> int | float | None:
        raise NotImplementedError

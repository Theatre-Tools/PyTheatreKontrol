from typing import TYPE_CHECKING

from pytk.av.projectors.projectorPower import _powerState

from ....av.projectors.projectorPower import ProjectorPowerControl
from ....core.exceptions import UnsupportedCapabilityError

if TYPE_CHECKING:
    from . import ChristieH


class ChristieHPower(ProjectorPowerControl):
    def __init__(self, projector: ChristieH):
        self.projector = projector
        self.state: _powerState = _powerState.UNKNOWN

    def power_on(self):
        self.projector._driver.poweron()

    def power_off(self):
        self.projector._driver.poweroff()

    def cool(self):
        raise UnsupportedCapabilityError(
            f"The selected projector {self.projector.model_name}, or it's Driver do not support that feature."
        )

    def get_power_state(self) -> _powerState:
        return self.projector._driver.get_raw_power_state()

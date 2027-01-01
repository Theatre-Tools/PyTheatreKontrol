from enum import Enum
from typing import Any, Optional

from pytk.av.projectors.lens import BaseLensDriver, Lens, LenseDetails, ShutterStates
from pytk.core.exceptions import DriverError, FeatureNotSupported, InvalidResponseError
from pytk.transport.serial import Serial

from .driver import encode, get_master_status


class LockStates(Enum):
    UNLOCKED = "unlocked"
    LOCKED = "locked"
    UNKNOWN = "unknown"


class ChristieHMountLensDriver(BaseLensDriver):
    """
    Driver for Christie H mount lenses
    """

    def __init__(self, conn: Serial):
        self.conn = conn

    def get_zoom(self) -> float:
        raise FeatureNotSupported("The Christie H series does not provide zoom feedback over it's API")

    def set_zoom(self, zoom: float) -> None:
        sendstring = f"(ZOM {zoom})"
        self.conn.send(encode(sendstring))

    def nudge_zoom_up(self):
        self.conn.send(b"(ZOM p)")

    def nudge_zoom_down(self):
        self.conn.send(b"(ZOM n)")

    def get_focus(self) -> float:
        raise FeatureNotSupported("The Christie H series does not support focus feedback over it's API")

    def set_focus(self, focus: float) -> None:
        sendstring = f"(FCS {focus})"
        with self.conn.conn as conn:
            conn.send(encode(sendstring))

    def nudge_focus_up(self):
        self.conn.send(b"(FCS p)")

    def nudge_focus_down(self):
        self.conn.send(b"(FCS n)")

    def get_shutter_state(self) -> ShutterStates:
        state = self.conn.dispatcher.call_handler.call("Shutter State", b"(SHU?)", b"SHU!")
        if state:
            try:
                if str(state).split("!")[1] == b"1":
                    return ShutterStates.CLOSED
                elif str(state).split("!")[1] == b"0":
                    return ShutterStates.OPEN
                else:
                    return ShutterStates.UNKNOWN
            except Exception as E:
                raise E
        else:
            raise InvalidResponseError("Response from the Projector was invalid or missing.")

    def set_shutter(self, shutter: bool):
        if shutter:
            self.conn.send(b"(SHU 1)")
        elif not shutter:
            self.conn.send(b"(SHU 0)")

    def get_lens_motors(self) -> LockStates:
        """Returns the current status of the motors."""
        """In Chrisites infinite wisdom, you can't just ask what the motor lock status is
        you have to ask what the entire projectors status is, and extract from that the motor status
        """
        status = get_master_status(self.conn)
        lockstate = next((d for d in status if d.parameter == "Lens Lock Setting"), None)
        if lockstate and lockstate.value == "Allow":
            return LockStates.UNLOCKED
        elif lockstate:
            return LockStates.LOCKED
        else:
            return LockStates.UNKNOWN

    def set_lens_motors(self, setting: LockStates):
        try:
            if setting == LockStates.LOCKED:
                self.conn.send(b"(LCB+LOCK 1)")
            elif setting == LockStates.UNLOCKED:
                self.conn.send(b"(LCB+LOCK 0)")
            else:
                raise DriverError("You can't set the lock status to unknown, that would be silly, wouldn't it.")
        except Exception as e:
            raise e

    def home(self):
        """Homes all the motors for the lens. Will remove all focus and zoom data unless saved as a preset."""
        self.conn.send(b"(LCB+HOME 1)")

    def save_preset(self):
        self.conn.send(b"(LMS)")

    def apply_preset(self):
        self.conn.send(b"(LMA)")


class ChristieLensMotors:
    def __init__(self, driver: ChristieHMountLensDriver):
        self.driver = driver
        self.state = LockStates.UNKNOWN

    def __repr__(self) -> str:
        return self.state.value

    def lock(self):
        self.driver.set_lens_motors(LockStates.LOCKED)

    def unlock(self):
        self.driver.set_lens_motors(LockStates.UNLOCKED)

    def home(self):
        """Homes all lense motors, use with caution if you haven't saved your lens configuration as a preset."""
        self.driver.home()

    def save(self):
        """Saves the current lense positions as the preset."""
        self.driver.save_preset()

    def load(self):
        """Loads the currently stored lens positions."""
        self.driver.apply_preset()

    def apply_preset(self):
        """Applies the currently stored lens positions."""
        self.driver.apply_preset()


class Zoom:
    def __init__(self, driver: ChristieHMountLensDriver):
        self.driver = driver

    def __call__(self, zoom: Optional[float] = None) -> Any:
        if zoom:
            self.driver.set_zoom(zoom)
        else:
            return self.driver.get_zoom()

    def get(self):
        return self.driver.get_zoom()

    def set(self, zoom: float):
        self.driver.set_zoom(zoom)

    def nudge_up(self):
        self.driver.nudge_zoom_up()

    def nudge_down(self):
        self.driver.nudge_zoom_down()


class Focus:
    def __init__(self, driver: ChristieHMountLensDriver):
        self.driver = driver

    def __call__(self, focus: Optional[float] = None) -> Any:
        if focus:
            self.driver.set_focus(focus)
        else:
            return self.driver.get_focus()

    def get(self):
        return self.driver.get_focus()

    def set(self, focus: float):
        self.driver.set_focus(focus)

    def nudge_up(self):
        self.driver.nudge_focus_up()

    def nudge_down(self):
        self.driver.nudge_focus_down()


class ChristieHMountLens(Lens):
    def __init__(self, driver: ChristieHMountLensDriver, details: LenseDetails):
        self.lens_motors = ChristieLensMotors(driver)
        self.zoom = Zoom(driver)
        self.focus = Focus(driver)
        super().__init__(driver, details)

    def set_zoom(self, zoom: float) -> None:
        return super().set_zoom(zoom)

    def set_focus(self, focus: float) -> None:
        return super().set_focus(focus)

    @property
    def get_zoom(self) -> float:
        return super().get_zoom

    @property
    def get_focus(self) -> float:
        return super().get_focus

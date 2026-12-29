from pytk.transport.serial import SerialTCP

from ....av.projectors.lens import BaseLensDriver, ShutterStates
from ....core.exceptions import FeatureNotSupported, InvalidResponseError
from .driver import encode


class ChristieHMountLens(BaseLensDriver):
    """
    Driver for Christie H mount lenses
    """

    def __init__(self, conn: SerialTCP):
        self.conn = conn

    def get_zoom(self) -> float:
        raise FeatureNotSupported("The Christie H series does not provide zoom feedback over it's API")

    def set_zoom(self, zoom: float) -> None:
        sendstring = f"(ZOM {zoom})"
        self.conn.send(encode(sendstring))

    def get_focus(self) -> float:
        raise FeatureNotSupported("The Christie H series does not support focus feedback over it's API")

    def set_focus(self, focus: float) -> None:
        sendstring = f"(FCS {focus})"
        with self.conn.conn as conn:
            conn.send(encode(sendstring))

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

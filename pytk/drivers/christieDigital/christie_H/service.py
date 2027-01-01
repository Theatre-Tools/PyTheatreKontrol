from ....core.exceptions import UnsupportedCapabilityError
from . import ChristieH
from .driver import Christie_H_TestPatterns


class Christie_H_Service_commands:
    def __init__(self, projector: ChristieH):
        self.projector = projector
        self.driver = projector._driver

    def enable_service_mode(self):
        self.driver.set_service_mode()

    def disable_service_mode(self):
        raise UnsupportedCapabilityError(
            f"The selected projector {self.projector.model_name}, or it's Driver do not support that function."
        )
    def set_test_pattern(self, pattern: Christie_H_TestPatterns | None = None):
        self.driver.set_test_patterm(pattern)

    def get_current_configuration(self) -> list[bytes] | bytes | None:
        """Returns the current configuration. REQUIRES SERVICE MODE."""
        config = self.driver.get_current_configuration()
        return config
    def set_pc_mode(self, enable: bool):
        """Enables or disables PC mode. REQUIRES SERVICE MODE."""
        self.driver.set_pc_mode(enable)



class PyTKError(Exception):
    """Base class for all PyTK exceptions."""

    pass


class UnsupportedCapabilityError(PyTKError):
    """Raised when a feature is not supported by a device."""

    pass


class ConnectionError(PyTKError):
    pass


class DeviceOfflineError(ConnectionError):
    pass


class AuthenticationError(ConnectionError):
    pass


class TimeoutError(ConnectionError):
    pass


class ProtocolError(PyTKError):
    pass


class InvalidResponseError(ProtocolError):
    pass


class ChecksumError(ProtocolError):
    pass


class ConfigurationError(PyTKError):
    pass


class DriverNotFoundError(ConfigurationError):
    pass


class InvalidConfigurationError(ConfigurationError):
    pass


class InvalidStateError(PyTKError):
    pass


class DriverError(PyTKError):
    pass


class BusyError(PyTKError):
    pass

class FeatureNotSupported(PyTKError):
    pass

class SerialTransportError(PyTKError):
    """Base exception for all serial transport errors."""

class SerialConnectionError(SerialTransportError):
    """Raised when connecting or disconnecting fails."""

class SerialNotConnectedError(SerialTransportError):
    """Raised when attempting an operation on a closed transport."""

class SerialIOError(SerialTransportError):
    """Raised when reading or writing data fails."""

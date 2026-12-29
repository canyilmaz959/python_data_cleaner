"""Application-specific exceptions."""


class CleanerError(Exception):
    """Base exception for data cleaner failures."""


class InvalidExtensionError(CleanerError):
    """Raised when an unsupported file format is provided."""


class EmptyFileError(CleanerError):
    """Raised when a file has no usable table structure."""


class ExportError(CleanerError):
    """Raised when an output file cannot be written."""


class OutputExistsError(ExportError):
    """Raised when an output file already exists and overwrite was not approved."""


class SourceOverwriteError(ExportError):
    """Raised when an output path is the source file."""

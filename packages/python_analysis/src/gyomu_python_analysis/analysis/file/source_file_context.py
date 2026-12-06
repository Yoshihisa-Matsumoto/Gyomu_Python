from griffe import Module
from gyomu_schema.schemas.python.types import SourceRelativePath


class SourceFileContext:
    """Represents the context of a source file, including its module representation
    and relative path.
    """

    module: Module
    """The parsed module representation."""

    path: SourceRelativePath
    """The source-relative path of the file."""

    def __init__(self, module: Module, path: SourceRelativePath) -> None:
        self.module = module
        self.path = path

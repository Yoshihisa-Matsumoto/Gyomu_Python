from datetime import datetime

from gyomu_schema.error.base import BaseError
from project_a3.module import FileSnapshot
from pydantic import BaseModel


class ProductA(BaseModel):
    composite_name: str


def create_base_error() -> BaseError:
    return BaseError(message="abc")


def create_file_snapshot(
    raw_hash: str = "ABCDE",
    modified_at: datetime = datetime.now(),
) -> FileSnapshot:
    return FileSnapshot(
        raw_hash=raw_hash,
        modified_at=modified_at,
    )

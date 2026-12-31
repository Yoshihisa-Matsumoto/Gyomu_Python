from pydantic import BaseModel


class FileSymbolIndex(BaseModel):
    file_size: int
    modified_time_ns: int
    symbol_names: tuple[str, ...]

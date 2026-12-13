from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator, AsyncIterator


def simple_with(path: Path) -> str:
    with path.open("r") as file:
        return file.read()


def with_as(path: Path) -> str:
    with path.open("r") as file:
        content = file.read()
    return content


def with_multiple(path1: Path, path2: Path) -> str:
    with path1.open("r") as file1, path2.open("r") as file2:
        return file1.read() + file2.read()


def with_without_as(path: Path) -> None:
    with path.open("r"):
        pass


def nested_with(path1: Path, path2: Path) -> str:
    with path1.open("r") as file1:
        with path2.open("r") as file2:
            return file1.read() + file2.read()


def with_multiple_statements(path: Path) -> str:
    with path.open("r") as file:
        content = file.read()
        content = content.strip()
        return content


@asynccontextmanager
async def open_async(path: Path) -> AsyncGenerator[str, None]:
    content = path.read_text()
    yield content


async def simple_async_with(path: Path) -> str:
    async with open_async(path) as content:
        return content


async def async_with_as(path: Path) -> str:
    async with open_async(path) as content:
        result = content.strip()
    return result


async def async_with_multiple(
    path1: Path,
    path2: Path,
) -> str:
    async with (
        open_async(path1) as content1,
        open_async(path2) as content2,
    ):
        return content1 + content2


async def async_with_without_as(path: Path) -> None:
    async with open_async(path):
        pass


async def nested_async_with(
    path1: Path,
    path2: Path,
) -> str:
    async with open_async(path1) as content1:
        async with open_async(path2) as content2:
            return content1 + content2

async def async_with_multiple_statements(path: Path) -> str:
    async with open_async(path) as content:
        result = content.strip()
        result = result.lower()
        return result

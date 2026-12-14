#!/usr/bin/env python3
"""Minimal libimobiledevice House Arrest/AFC binding for app Documents."""

from __future__ import annotations

import ctypes
import ctypes.util
import os
import threading
from dataclasses import dataclass
from typing import BinaryIO, Iterator


CHUNK_SIZE = 1024 * 1024


def _find_library(env_name: str, name: str, candidates: tuple[str, ...]) -> str:
    override = os.environ.get(env_name)
    if override:
        return override
    for candidate in candidates:
        if os.path.exists(candidate):
            return candidate
    discovered = ctypes.util.find_library(name)
    if discovered:
        return discovered
    raise RuntimeError(
        f"Cannot find {name}. Install libimobiledevice with Homebrew or set {env_name}."
    )


class AFCError(RuntimeError):
    def __init__(self, operation: str, code: int):
        super().__init__(f"{operation} failed with AFC error {code}")
        self.operation = operation
        self.code = code


@dataclass(frozen=True)
class FileInfo:
    path: str
    is_dir: bool
    size: int
    mtime: float


class AppDocumentsAFC:
    """A serialized AFC connection scoped to an app's shared Documents area."""

    def __init__(self, app_id: str, udid: str | None = None):
        libimobile = _find_library(
            "LIBIMOBILEDEVICE_DYLIB",
            "imobiledevice-1.0",
            (
                "/opt/homebrew/lib/libimobiledevice-1.0.dylib",
                "/usr/local/lib/libimobiledevice-1.0.dylib",
            ),
        )
        libplist = _find_library(
            "LIBPLIST_DYLIB",
            "plist-2.0",
            (
                "/opt/homebrew/lib/libplist-2.0.dylib",
                "/usr/local/lib/libplist-2.0.dylib",
            ),
        )
        self.lib = ctypes.CDLL(libimobile)
        self.plist = ctypes.CDLL(libplist)
        self.lock = threading.RLock()
        self.device = ctypes.c_void_p()
        self.house = ctypes.c_void_p()
        self.client = ctypes.c_void_p()
        self._configure_api()

        code = self.lib.idevice_new_with_options(
            ctypes.byref(self.device), udid.encode() if udid else None, 1 << 1
        )
        if code != 0:
            raise RuntimeError(f"connect USB iPhone failed with device error {code}")
        code = self.lib.house_arrest_client_start_service(
            self.device, ctypes.byref(self.house), b"iphone-files-usb-mount"
        )
        if code != 0:
            self.close()
            raise RuntimeError(f"start House Arrest failed with error {code}")
        code = self.lib.house_arrest_send_command(
            self.house, b"VendDocuments", app_id.encode()
        )
        if code != 0:
            self.close()
            raise RuntimeError(f"VendDocuments failed with error {code}")
        result = ctypes.c_void_p()
        code = self.lib.house_arrest_get_result(self.house, ctypes.byref(result))
        if code != 0:
            self.close()
            raise RuntimeError(f"read VendDocuments result failed with error {code}")
        if result:
            self.plist.plist_free(result)
        code = self.lib.afc_client_new_from_house_arrest_client(
            self.house, ctypes.byref(self.client)
        )
        if code != 0:
            self.close()
            raise AFCError("open app Documents", code)

    def _configure_api(self) -> None:
        void_pp = ctypes.POINTER(ctypes.c_void_p)
        char_ppp = ctypes.POINTER(ctypes.POINTER(ctypes.c_char_p))
        self.lib.idevice_new_with_options.argtypes = [void_pp, ctypes.c_char_p, ctypes.c_int]
        self.lib.idevice_new_with_options.restype = ctypes.c_int
        self.lib.idevice_free.argtypes = [ctypes.c_void_p]
        self.lib.idevice_free.restype = ctypes.c_int
        self.lib.house_arrest_client_start_service.argtypes = [
            ctypes.c_void_p, void_pp, ctypes.c_char_p
        ]
        self.lib.house_arrest_client_start_service.restype = ctypes.c_int
        self.lib.house_arrest_send_command.argtypes = [
            ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p
        ]
        self.lib.house_arrest_send_command.restype = ctypes.c_int
        self.lib.house_arrest_get_result.argtypes = [ctypes.c_void_p, void_pp]
        self.lib.house_arrest_get_result.restype = ctypes.c_int
        self.lib.house_arrest_client_free.argtypes = [ctypes.c_void_p]
        self.lib.house_arrest_client_free.restype = ctypes.c_int
        self.lib.afc_client_new_from_house_arrest_client.argtypes = [
            ctypes.c_void_p, void_pp
        ]
        self.lib.afc_client_new_from_house_arrest_client.restype = ctypes.c_int
        self.lib.afc_client_free.argtypes = [ctypes.c_void_p]
        self.lib.afc_client_free.restype = ctypes.c_int
        self.plist.plist_free.argtypes = [ctypes.c_void_p]
        self.plist.plist_free.restype = None

        self.lib.afc_read_directory.argtypes = [
            ctypes.c_void_p, ctypes.c_char_p, char_ppp
        ]
        self.lib.afc_read_directory.restype = ctypes.c_int
        self.lib.afc_get_file_info.argtypes = [
            ctypes.c_void_p, ctypes.c_char_p, char_ppp
        ]
        self.lib.afc_get_file_info.restype = ctypes.c_int
        self.lib.afc_dictionary_free.argtypes = [ctypes.POINTER(ctypes.c_char_p)]
        self.lib.afc_dictionary_free.restype = ctypes.c_int
        self.lib.afc_file_open.argtypes = [
            ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int,
            ctypes.POINTER(ctypes.c_uint64),
        ]
        self.lib.afc_file_open.restype = ctypes.c_int
        self.lib.afc_file_close.argtypes = [ctypes.c_void_p, ctypes.c_uint64]
        self.lib.afc_file_close.restype = ctypes.c_int
        self.lib.afc_file_seek.argtypes = [
            ctypes.c_void_p, ctypes.c_uint64, ctypes.c_int64, ctypes.c_int
        ]
        self.lib.afc_file_seek.restype = ctypes.c_int
        self.lib.afc_file_read.argtypes = [
            ctypes.c_void_p, ctypes.c_uint64, ctypes.c_void_p,
            ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32),
        ]
        self.lib.afc_file_read.restype = ctypes.c_int
        self.lib.afc_file_write.argtypes = [
            ctypes.c_void_p, ctypes.c_uint64, ctypes.c_void_p,
            ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32),
        ]
        self.lib.afc_file_write.restype = ctypes.c_int
        for name in ("afc_make_directory", "afc_remove_path_and_contents"):
            fn = getattr(self.lib, name)
            fn.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
            fn.restype = ctypes.c_int
        self.lib.afc_rename_path.argtypes = [
            ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p
        ]
        self.lib.afc_rename_path.restype = ctypes.c_int

    @staticmethod
    def _path(path: str) -> bytes:
        return path.encode("utf-8", "surrogateescape")

    def _strings(self, pointer: ctypes.POINTER(ctypes.c_char_p)) -> list[str]:
        values: list[str] = []
        index = 0
        try:
            while pointer[index]:
                values.append(pointer[index].decode("utf-8", "surrogateescape"))
                index += 1
        finally:
            self.lib.afc_dictionary_free(pointer)
        return values

    def stat(self, path: str) -> FileInfo:
        with self.lock:
            pointer = ctypes.POINTER(ctypes.c_char_p)()
            code = self.lib.afc_get_file_info(
                self.client, self._path(path), ctypes.byref(pointer)
            )
            if code != 0:
                raise AFCError("stat", code)
            values = self._strings(pointer)
            fields = dict(zip(values[::2], values[1::2]))
            is_dir = fields.get("st_ifmt") == "S_IFDIR"
            mtime_ns = int(fields.get("st_mtime", "0"))
            return FileInfo(
                path=path,
                is_dir=is_dir,
                size=0 if is_dir else int(fields.get("st_size", "0")),
                mtime=mtime_ns / 1_000_000_000,
            )

    def listdir(self, path: str) -> list[str]:
        with self.lock:
            pointer = ctypes.POINTER(ctypes.c_char_p)()
            code = self.lib.afc_read_directory(
                self.client, self._path(path), ctypes.byref(pointer)
            )
            if code != 0:
                raise AFCError("list directory", code)
            return [item for item in self._strings(pointer) if item not in (".", "..")]

    def read(self, path: str, start: int, length: int) -> Iterator[bytes]:
        with self.lock:
            handle = ctypes.c_uint64()
            code = self.lib.afc_file_open(
                self.client, self._path(path), 1, ctypes.byref(handle)
            )
            if code != 0:
                raise AFCError("open for read", code)
            try:
                if start:
                    code = self.lib.afc_file_seek(self.client, handle.value, start, 0)
                    if code != 0:
                        raise AFCError("seek", code)
                remaining = length
                while remaining:
                    wanted = min(CHUNK_SIZE, remaining)
                    buffer = ctypes.create_string_buffer(wanted)
                    count = ctypes.c_uint32()
                    code = self.lib.afc_file_read(
                        self.client, handle.value, buffer, wanted, ctypes.byref(count)
                    )
                    if code not in (0, 14):
                        raise AFCError("read", code)
                    if not count.value:
                        break
                    yield buffer.raw[:count.value]
                    remaining -= count.value
            finally:
                self.lib.afc_file_close(self.client, handle.value)

    def write_stream(self, path: str, source: BinaryIO, length: int) -> None:
        with self.lock:
            handle = ctypes.c_uint64()
            code = self.lib.afc_file_open(
                self.client, self._path(path), 4, ctypes.byref(handle)
            )
            if code != 0:
                raise AFCError("open for write", code)
            try:
                remaining = length
                while remaining:
                    chunk = source.read(min(CHUNK_SIZE, remaining))
                    if not chunk:
                        raise ConnectionError("request body ended early")
                    offset = 0
                    while offset < len(chunk):
                        data = chunk[offset:]
                        buffer = ctypes.create_string_buffer(data)
                        count = ctypes.c_uint32()
                        code = self.lib.afc_file_write(
                            self.client, handle.value, buffer, len(data),
                            ctypes.byref(count),
                        )
                        if code != 0:
                            raise AFCError("write", code)
                        if not count.value:
                            raise AFCError("write zero bytes", 5)
                        offset += count.value
                    remaining -= len(chunk)
            finally:
                self.lib.afc_file_close(self.client, handle.value)

    def mkdir(self, path: str) -> None:
        with self.lock:
            code = self.lib.afc_make_directory(self.client, self._path(path))
            if code != 0:
                raise AFCError("make directory", code)

    def remove(self, path: str) -> None:
        with self.lock:
            code = self.lib.afc_remove_path_and_contents(self.client, self._path(path))
            if code != 0:
                raise AFCError("remove", code)

    def rename(self, old: str, new: str) -> None:
        with self.lock:
            code = self.lib.afc_rename_path(
                self.client, self._path(old), self._path(new)
            )
            if code != 0:
                raise AFCError("rename", code)

    def close(self) -> None:
        with self.lock:
            if self.client:
                self.lib.afc_client_free(self.client)
                self.client = ctypes.c_void_p()
            if self.house:
                self.lib.house_arrest_client_free(self.house)
                self.house = ctypes.c_void_p()
            if self.device:
                self.lib.idevice_free(self.device)
                self.device = ctypes.c_void_p()

#!/usr/bin/env python3
"""Expose an iPhone app's shared Documents subdirectory over localhost WebDAV."""

from __future__ import annotations

import argparse
import email.utils
import hashlib
import html
import mimetypes
import posixpath
import re
import signal
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from iphone_afc import AFCError, AppDocumentsAFC, FileInfo


class Handler(BaseHTTPRequestHandler):
    server_version = "iPhoneFilesUSB/1.0"
    protocol_version = "HTTP/1.1"

    @property
    def afc(self) -> AppDocumentsAFC:
        return self.server.afc  # type: ignore[attr-defined]

    @property
    def root(self) -> str:
        return self.server.root  # type: ignore[attr-defined]

    def log_message(self, fmt: str, *args) -> None:
        return

    def _discard_body(self) -> None:
        remaining = int(self.headers.get("Content-Length", "0") or "0")
        while remaining:
            data = self.rfile.read(min(65536, remaining))
            if not data:
                break
            remaining -= len(data)

    def _path(self, raw_target: str | None = None) -> str:
        raw = urllib.parse.urlsplit(raw_target or self.path).path
        decoded = urllib.parse.unquote(raw)
        normalized = posixpath.normpath("/" + decoded.lstrip("/"))
        if normalized in ("/..",) or normalized.startswith("/../"):
            raise ValueError("path traversal")
        return self.root if normalized == "/" else self.root + normalized

    def _href(self, info: FileInfo) -> str:
        relative = info.path[len(self.root):] or "/"
        href = urllib.parse.quote(relative, safe="/!$&'()*+,;=:@")
        return href + "/" if info.is_dir and not href.endswith("/") else href

    def _empty(self, status: int, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Length", "0")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()

    def _error(self, exc: Exception) -> None:
        if isinstance(exc, AFCError) and exc.code == 8:
            self._empty(404)
        elif isinstance(exc, AFCError) and exc.code == 10:
            self._empty(403)
        elif isinstance(exc, ValueError):
            self._empty(400)
        else:
            print(f"ERROR: {exc}", flush=True)
            self._empty(500)

    def do_OPTIONS(self) -> None:
        self._discard_body()
        self.send_response(200)
        self.send_header(
            "Allow", "OPTIONS, PROPFIND, HEAD, GET, PUT, MKCOL, DELETE, MOVE, LOCK, UNLOCK"
        )
        self.send_header("DAV", "1, 2")
        self.send_header("MS-Author-Via", "DAV")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _xml_item(self, info: FileInfo) -> str:
        href = html.escape(self._href(info))
        name = html.escape(posixpath.basename(info.path) or "iPhone Files")
        modified = email.utils.formatdate(info.mtime, usegmt=True)
        etag = hashlib.sha1(
            f"{info.path}:{info.size}:{info.mtime}".encode()
        ).hexdigest()
        resource = "<D:collection/>" if info.is_dir else ""
        return (
            "<D:response>"
            f"<D:href>{href}</D:href><D:propstat><D:prop>"
            f"<D:displayname>{name}</D:displayname>"
            f"<D:resourcetype>{resource}</D:resourcetype>"
            f"<D:getcontentlength>{info.size}</D:getcontentlength>"
            f"<D:getlastmodified>{modified}</D:getlastmodified>"
            f'<D:getetag>"{etag}"</D:getetag>'
            "</D:prop><D:status>HTTP/1.1 200 OK</D:status></D:propstat>"
            "</D:response>"
        )

    def do_PROPFIND(self) -> None:
        self._discard_body()
        try:
            path = self._path()
            base = self.afc.stat(path)
            entries = [base]
            if self.headers.get("Depth", "infinity") != "0" and base.is_dir:
                for name in self.afc.listdir(path):
                    try:
                        entries.append(self.afc.stat(posixpath.join(path, name)))
                    except AFCError:
                        continue
            body = (
                '<?xml version="1.0" encoding="utf-8"?>'
                '<D:multistatus xmlns:D="DAV:">'
                + "".join(self._xml_item(item) for item in entries)
                + "</D:multistatus>"
            ).encode()
            self.send_response(207)
            self.send_header("Content-Type", "application/xml; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception as exc:
            self._error(exc)

    def _serve_file(self, body: bool) -> None:
        try:
            info = self.afc.stat(self._path())
            if info.is_dir:
                self._empty(405)
                return
            start, end, status = 0, max(0, info.size - 1), 200
            value = self.headers.get("Range")
            if value:
                match = re.fullmatch(r"bytes=(\d*)-(\d*)", value.strip())
                if not match:
                    self._empty(416, {"Content-Range": f"bytes */{info.size}"})
                    return
                if match.group(1):
                    start = int(match.group(1))
                    end = int(match.group(2)) if match.group(2) else end
                else:
                    start = max(0, info.size - int(match.group(2)))
                end = min(end, info.size - 1)
                if start > end or start >= info.size:
                    self._empty(416, {"Content-Range": f"bytes */{info.size}"})
                    return
                status = 206
            length = 0 if info.size == 0 else end - start + 1
            self.send_response(status)
            self.send_header(
                "Content-Type", mimetypes.guess_type(info.path)[0] or "application/octet-stream"
            )
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(length))
            self.send_header("Last-Modified", email.utils.formatdate(info.mtime, usegmt=True))
            if status == 206:
                self.send_header("Content-Range", f"bytes {start}-{end}/{info.size}")
            self.end_headers()
            if body:
                for chunk in self.afc.read(info.path, start, length):
                    self.wfile.write(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as exc:
            self._error(exc)

    def do_GET(self) -> None:
        self._serve_file(True)

    def do_HEAD(self) -> None:
        self._serve_file(False)

    def do_PUT(self) -> None:
        try:
            if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
                self._empty(411)
                return
            length = int(self.headers.get("Content-Length", "0") or "0")
            path = self._path()
            existed = True
            try:
                self.afc.stat(path)
            except AFCError as exc:
                if exc.code != 8:
                    raise
                existed = False
            self.afc.write_stream(path, self.rfile, length)
            self._empty(204 if existed else 201)
        except Exception as exc:
            self._error(exc)

    def do_MKCOL(self) -> None:
        self._discard_body()
        try:
            self.afc.mkdir(self._path())
            self._empty(201)
        except Exception as exc:
            self._error(exc)

    def do_DELETE(self) -> None:
        self._discard_body()
        try:
            path = self._path()
            if path == self.root:
                self._empty(403)
                return
            self.afc.remove(path)
            self._empty(204)
        except Exception as exc:
            self._error(exc)

    def do_MOVE(self) -> None:
        self._discard_body()
        try:
            destination = self.headers.get("Destination")
            if not destination:
                self._empty(400)
                return
            old, new = self._path(), self._path(destination)
            if old == self.root or new == self.root:
                self._empty(403)
                return
            existed = True
            try:
                self.afc.stat(new)
            except AFCError as exc:
                if exc.code != 8:
                    raise
                existed = False
            if existed and self.headers.get("Overwrite", "T") == "F":
                self._empty(412)
                return
            if existed:
                self.afc.remove(new)
            self.afc.rename(old, new)
            self._empty(204 if existed else 201)
        except Exception as exc:
            self._error(exc)

    def do_LOCK(self) -> None:
        self._discard_body()
        token = "opaquelocktoken:iphone-files-local"
        body = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<D:prop xmlns:D="DAV:"><D:lockdiscovery><D:activelock>'
            '<D:locktype><D:write/></D:locktype>'
            '<D:lockscope><D:exclusive/></D:lockscope>'
            f"<D:locktoken><D:href>{token}</D:href></D:locktoken>"
            "</D:activelock></D:lockdiscovery></D:prop>"
        ).encode()
        self.send_response(200)
        self.send_header("Lock-Token", f"<{token}>")
        self.send_header("Content-Type", "application/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_UNLOCK(self) -> None:
        self._discard_body()
        self._empty(204)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, afc: AppDocumentsAFC, root: str):
        super().__init__(address, Handler)
        self.afc = afc
        self.root = root

    def handle_error(self, request, client_address) -> None:
        error = sys.exc_info()[1]
        if isinstance(error, (BrokenPipeError, ConnectionResetError)):
            return
        super().handle_error(request, client_address)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=19876)
    parser.add_argument("--udid")
    parser.add_argument("--app-id", default="com.foobar2000.mobile")
    parser.add_argument("--root", default="/Documents/Music")
    args = parser.parse_args()
    if args.host not in ("127.0.0.1", "::1", "localhost"):
        parser.error("the bridge only permits a loopback listener")
    root = posixpath.normpath("/" + args.root.lstrip("/"))
    afc = AppDocumentsAFC(args.app_id, args.udid)
    afc.stat(root)
    afc.listdir(root)
    server = Server((args.host, args.port), afc, root)

    def stop(_signum, _frame):
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print(
        f"{args.app_id}:{root} ready at http://{args.host}:{args.port}/",
        flush=True,
    )
    try:
        server.serve_forever()
    finally:
        server.server_close()
        afc.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

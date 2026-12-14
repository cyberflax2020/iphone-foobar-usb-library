#!/usr/bin/env python3
"""Build a local M3U by enumerating an iPhone app directory over USB."""

from __future__ import annotations

import argparse
import os
import posixpath
import sys
from collections import Counter

from iphone_afc import AFCError, AppDocumentsAFC


AUDIO_EXTENSIONS = {
    ".aac", ".ac3", ".aif", ".aiff", ".alac", ".ape", ".dff", ".dsf",
    ".eac3", ".flac", ".m4a", ".m4b", ".mp2", ".mp3", ".mp4", ".mpc",
    ".oga", ".ogg", ".opus", ".tak", ".tta", ".wav", ".wave", ".wma",
    ".wv",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app-id", default="com.foobar2000.mobile")
    parser.add_argument("--source", default="/Documents/Music")
    parser.add_argument("--mount-point", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--udid")
    args = parser.parse_args()
    source = posixpath.normpath("/" + args.source.lstrip("/"))
    target = os.path.abspath(os.path.expanduser(args.output))
    mount_point = os.path.abspath(os.path.expanduser(args.mount_point))
    afc = AppDocumentsAFC(args.app_id, args.udid)
    tracks: list[str] = []
    extensions: Counter[str] = Counter()
    skipped: Counter[str] = Counter()
    directories = 0

    def walk(directory: str) -> None:
        nonlocal directories
        directories += 1
        for name in afc.listdir(directory):
            if name.startswith("."):
                continue
            path = posixpath.join(directory, name)
            try:
                info = afc.stat(path)
            except AFCError as exc:
                print(f"skip unreadable: {path} ({exc})", file=sys.stderr, flush=True)
                continue
            if info.is_dir:
                walk(path)
                continue
            extension = posixpath.splitext(name)[1].lower()
            if extension in AUDIO_EXTENSIONS:
                relative = path.removeprefix(source + "/")
                tracks.append(posixpath.join(mount_point, relative))
                extensions[extension or "(none)"] += 1
                if len(tracks) % 500 == 0:
                    print(
                        f"indexed {len(tracks)} tracks across {directories} folders",
                        flush=True,
                    )
            else:
                skipped[extension or "(none)"] += 1

    try:
        walk(source)
        tracks.sort(key=lambda value: value.casefold())
        lines = ["#EXTM3U", "#EXTENC:UTF-8", *tracks, ""]
        payload = "\r\n".join(lines).encode("utf-8-sig")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        temporary = target + ".tmp"
        with open(temporary, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
        result_size = os.path.getsize(target)
        if result_size != len(payload):
            raise RuntimeError(
                f"playlist verification failed: wrote {len(payload)}, found {result_size}"
            )
        print(f"playlist: {target}")
        print(f"tracks: {len(tracks)}")
        print(f"folders: {directories}")
        print(f"bytes: {result_size}")
        print(
            "formats: "
            + ", ".join(f"{ext}={count}" for ext, count in sorted(extensions.items()))
        )
        if skipped:
            print(
                "skipped non-audio: "
                + ", ".join(f"{ext}={count}" for ext, count in sorted(skipped.items()))
            )
        return 0
    finally:
        afc.close()


if __name__ == "__main__":
    raise SystemExit(main())

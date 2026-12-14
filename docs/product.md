# Product overview

## Product promise

Use a large iPhone foobar2000 library from a Mac as if it were a desktop
folder, while keeping the iPhone as the only persistent source of truth.

The product combines mounting and indexing because users experience them as
one workflow: connect the phone, access the library, and play the whole catalog.

## User problem

The default Apple workflow has three gaps:

1. Finder File Sharing is designed around copying, not a reusable mounted path.
2. The iOS Files root is sandboxed and cannot be exposed as a USB disk.
3. Dragging several large folders into desktop foobar2000 causes slow recursive
   discovery before the playlist is usable.

Cloud sync and LAN file servers solve a different problem. They introduce a
second persistent copy or a network dependency, which this product explicitly
avoids.

## Core journey

1. The user moves the desired folder into a Files-visible, File Sharing-enabled
   app such as foobar2000 mobile.
2. The user connects and unlocks the iPhone.
3. `start.command` exposes that folder at a stable desktop path.
4. Finder and Mac applications read and write the iPhone copy through that path.
5. `build_m3u.py` expands the full music tree into one local playlist index.
6. The user opens the M3U in desktop foobar2000.
7. `stop.command` safely unmounts the volume before the cable is removed.

## Product capabilities

### USB library mount

- Stable desktop path for Mac applications
- Read, range-read, write, mkdir, delete, and move operations
- Unicode paths and large media files
- No iCloud, LAN transfer, or kernel extension

### Playlist accelerator

- Direct recursive enumeration through AFC
- Common audio-format filtering
- Deterministic, duplicate-free ordering
- UTF-8 M3U output with absolute paths to the mounted volume
- Atomic replacement of the target playlist

## Success criteria

- The mounted folder lists the same files visible in the iOS app folder.
- Reading a byte range from the desktop path returns bytes from the iPhone file.
- The bridge binds only to a loopback address.
- The generated playlist contains one entry per discovered audio file, no
  duplicate paths, and no personal data embedded in the project source.
- Stopping the product unmounts the desktop path without deleting iPhone files.

## Non-goals

- Bypassing iOS sandboxing or mounting the root of `On My iPhone`
- Synchronizing or backing up the music library
- Eliminating all macOS/player temporary caching
- Replacing foobar2000's own tag or duration parsing
- Supporting wireless access

## Known experience limits

The M3U removes recursive folder discovery, but a player can still open every
track to read tags and durations. This is especially visible over a USB-backed
remote filesystem. Recent foobar2000 versions improve M3U loading behavior;
the first import can still take longer than subsequent cached openings.

[中文版](product.zh-CN.md)

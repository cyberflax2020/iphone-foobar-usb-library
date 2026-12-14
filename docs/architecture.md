# Architecture and data flow

## Components

| Component | Responsibility |
| --- | --- |
| `iphone_afc.py` | Minimal ctypes binding to libimobiledevice House Arrest and AFC APIs. |
| `webdav_bridge.py` | Maps a configured iPhone directory to a loopback-only WebDAV server. |
| `mount_webdav` | Built-in macOS client that presents WebDAV at a normal filesystem path. |
| LaunchAgent | Keeps the userspace bridge alive after the starting terminal exits. |
| `build_m3u.py` | Enumerates audio files over AFC and writes a local M3U atomically. |

## Mount path

```mermaid
sequenceDiagram
    participant U as User
    participant L as LaunchAgent
    participant H as House Arrest / AFC
    participant W as Local WebDAV
    participant M as macOS mount_webdav
    participant I as iPhone app Documents

    U->>L: start.command
    L->>H: VendDocuments(bundle ID)
    H->>I: Scope access to app container
    L->>W: Listen on 127.0.0.1
    U->>M: Mount local WebDAV URL
    M->>W: PROPFIND / GET / Range / PUT
    W->>H: AFC stat / list / read / write
    H->>I: Perform operation on original file
```

The AFC connection is serialized with a re-entrant lock because the WebDAV
server is threaded while the native AFC client is treated as a single ordered
transport.

## Playlist path

The playlist builder opens a separate House Arrest connection, walks the source
tree, filters file extensions, and converts every AFC path into an absolute path
under the configured desktop mount. Audio bytes are not read.

The output is written to `<target>.tmp`, flushed and fsynced, then atomically
renamed over the target. An interrupted generation therefore does not leave a
partially written playlist.

## Why WebDAV

macOS ships a WebDAV filesystem client. Using it avoids third-party filesystem
or kernel extensions, which is important on managed Macs where reduced startup
security is unavailable. The network protocol is used only on the loopback
interface; iPhone communication remains USB through usbmuxd/libimobiledevice.

## Filesystem semantics

Supported WebDAV methods include OPTIONS, PROPFIND, HEAD, GET, byte-range GET,
PUT, MKCOL, DELETE, MOVE, LOCK, and UNLOCK. The configured root itself cannot
be deleted or moved through the bridge.

[中文版](architecture.zh-CN.md)

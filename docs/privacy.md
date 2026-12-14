# Privacy and security

## Data handling

- Music remains on the iPhone unless the user explicitly copies it.
- The project has no analytics, telemetry, update service, or remote API.
- WebDAV is restricted in code to loopback addresses.
- The generated M3U contains local mount paths and should not be committed.
- Runtime logs stay under the current user's Application Support directory.

macOS, Finder, Quick Look, and media players can create temporary caches while
reading remote files. Finder can also write `.DS_Store` to a writable mounted
folder. Those behaviors are outside the bridge and should be considered when
choosing read/write access.

## Sensitive local configuration

`config.env` can contain an iPhone UDID. It is installed outside the repository
with mode `0600` and is ignored by Git. Do not paste runtime logs or generated
playlists into public bug reports without reviewing paths and filenames.

## Trust boundary

House Arrest grants access only to applications that explicitly enable iOS
File Sharing. This project does not bypass the iOS sandbox and cannot access
arbitrary Files app locations.

## Network boundary

`webdav_bridge.py` rejects non-loopback bind addresses. Do not modify this
restriction unless authentication, transport security, and a threat model are
added first.

[中文版](privacy.zh-CN.md)

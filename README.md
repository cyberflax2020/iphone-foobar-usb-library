# iPhone Foobar USB Library

Mount an iPhone foobar2000 music folder on the macOS desktop over USB, then
generate a ready-to-open local M3U playlist from the same library.

[![macOS](https://img.shields.io/badge/macOS-11%2B-black)](https://www.apple.com/macos/)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Why this exists

Apple does not expose the root of the iOS Files app as a USB disk. Finder can
copy files for apps that enable File Sharing, but it does not mount their
Documents folders as normal macOS paths. Large music libraries are also slow to
add to foobar2000 by dragging several folders because the player first has to
discover every file.

This project turns one Files-visible app directory into a desktop volume and
builds an M3U with every audio path already expanded.

## One product, two capabilities

| Capability | User outcome |
| --- | --- |
| USB library mount | Read and write the iPhone copy from Finder and Mac apps without iCloud, LAN transfer, or macFUSE. |
| Playlist accelerator | Enumerate the same iPhone library directly over USB and generate a local `Alltracks.m3u` without dragging folders into foobar2000. |

```mermaid
flowchart LR
    F[Files app<br/>foobar2000 / Music] -->|House Arrest + AFC over USB| B[Local bridge]
    B -->|WebDAV on 127.0.0.1 only| M[Desktop volume]
    M --> P[Mac foobar2000 / Finder]
    F -->|Fast directory enumeration| I[M3U index builder]
    I --> L[Local Alltracks.m3u]
    L --> P
```

Only one persistent copy of the music exists: the copy on the iPhone. macOS and
players may still create temporary read caches and Finder may write `.DS_Store`,
as with other remote volumes.

## Requirements

- macOS 11 or later
- Python 3.9 or later (the Apple Command Line Tools Python is sufficient)
- Homebrew
- An unlocked, trusted iPhone connected by USB
- An iOS app with both `UIFileSharingEnabled` and
  `LSSupportsOpeningDocumentsInPlace`

The defaults target foobar2000 mobile:

- Bundle ID: `com.foobar2000.mobile`
- Shared path: `/Documents/Music`

The bridge also works with other Files-visible apps when those values are
changed in `config.env`.

## Quick start

```bash
brew install libimobiledevice ideviceinstaller
git clone https://github.com/cyberflax2020/iphone-foobar-usb-library.git
cd iphone-foobar-usb-library
./scripts/install.command
./scripts/start.command
```

The default mount appears at `~/Desktop/iPhone Music`.

Before unplugging the phone:

```bash
./scripts/stop.command
```

## Generate the local Alltracks playlist

After mounting, run:

```bash
RUNTIME="$HOME/Library/Application Support/iPhoneFilesUSBMount"
python3 "$RUNTIME/build_m3u.py" \
  --mount-point "$HOME/Desktop/iPhone Music" \
  --output "$HOME/Documents/Alltracks.m3u"
open -a foobar2000 "$HOME/Documents/Alltracks.m3u"
```

The generator:

- walks the iPhone library through AFC instead of Finder;
- includes common playable audio formats;
- ignores hidden files, lyrics, and text files;
- writes UTF-8 with BOM and CRLF for broad M3U compatibility;
- writes atomically through a temporary file;
- never copies the audio files.

Opening a playlist may still make the player read tags and durations from each
track. foobar2000 2.26.1 and later contain an upstream fix for unnecessarily
slow M3U chapter scanning, so current versions are strongly recommended.

## Configuration

The installer creates:

`~/Library/Application Support/iPhoneFilesUSBMount/config.env`

Available settings:

```bash
IPHONE_APP_ID="com.foobar2000.mobile"
IPHONE_ROOT="/Documents/Music"
BRIDGE_PORT="19876"
MOUNT_NAME="iPhone Music"
IPHONE_UDID=""
```

Run `install.command` again after changing source code. Existing `config.env`
is preserved.

## Important boundaries

- This cannot mount arbitrary `Files > On My iPhone` storage. The folder must
  be inside an app that exposes its Documents container through File Sharing.
- The WebDAV listener is hard-limited to loopback (`127.0.0.1`, `::1`, or
  `localhost`). It is never shared to the LAN.
- This is a userspace bridge. It installs no kernel extension and does not
  require reduced startup security.
- Disconnect with `stop.command` before unplugging the iPhone.

## Documentation

- [Product overview](docs/product.md)
- [Architecture and data flow](docs/architecture.md)
- [Privacy and security](docs/privacy.md)
- [Troubleshooting](docs/troubleshooting.md)

## Uninstall

```bash
./scripts/uninstall.command
```

This removes the per-user LaunchAgent and runtime. Homebrew packages are left
installed because other software may use them.

## License

MIT. This project is not affiliated with Apple or foobar2000.

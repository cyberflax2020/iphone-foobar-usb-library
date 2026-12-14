# Troubleshooting

## The iPhone is not detected

1. Use a data-capable USB cable.
2. Unlock the iPhone.
3. Tap **Trust This Computer** if prompted.
4. Check `idevice_id -l` and `idevicepair validate`.

## `Permission denied (10)` when listing the app

Confirm the app declares both `UIFileSharingEnabled` and
`LSSupportsOpeningDocumentsInPlace`. Open the app once on the phone, keep the
phone unlocked, reconnect USB, and retry.

The House Arrest root can be the application container rather than the
Documents directory. For foobar2000 mobile, the common music path is
`/Documents/Music`, not `/Music`.

## The bridge starts in a terminal but exits in the background

macOS privacy controls can prevent LaunchAgents from running code under Desktop
or Documents. `install.command` copies the runtime into
`~/Library/Application Support/iPhoneFilesUSBMount` to avoid that restriction.

Inspect:

```bash
cat "$HOME/Library/Application Support/iPhoneFilesUSBMount/bridge.log"
launchctl print "gui/$(id -u)/com.local.iphone-files-usb-mount"
```

## Finder is slow or reads many files

Finder and Quick Look can request metadata or previews. Media players may also
read tags and durations for every M3U entry. The bridge streams these requests
from the phone, so the first access is slower than local SSD access.

Use a current foobar2000 release. Version 2.26.1 and later improve slow M3U
chapter scanning.

## Stale mount after unplugging

Reconnect the phone, then run `scripts/stop.command`. Always stop before
unplugging. If needed, unmount the exact configured mount point with `umount`.

[中文版](troubleshooting.zh-CN.md)

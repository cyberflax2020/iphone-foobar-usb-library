<p align="center">
  <img src="docs/assets/hero.svg" alt="iPhone Foobar USB Library — one iPhone library, mounted and indexed on Mac" width="100%">
</p>

<p align="center">
  <strong>One iPhone music library. Mount it on Mac, index it once, play it anywhere.</strong><br>
  一份 iPhone 音乐库：在 Mac 上直接挂载、一次索引、随处播放。
</p>

<p align="center">
  <a href="#english"><b>English</b></a> ·
  <a href="#中文"><b>中文</b></a> ·
  <a href="docs/product.md">Product / 产品</a> ·
  <a href="docs/architecture.md">Architecture / 架构</a> ·
  <a href="docs/troubleshooting.md">Troubleshooting / 排障</a>
</p>

<p align="center">
  <img alt="macOS 11+" src="https://img.shields.io/badge/macOS-11%2B-black?style=flat-square">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square">
  <img alt="No kernel extension" src="https://img.shields.io/badge/kernel%20extension-none-2f855a?style=flat-square">
  <img alt="Language EN and Chinese" src="https://img.shields.io/badge/lang-EN%20%7C%20中文-c8ec64?labelColor=171b18&style=flat-square">
  <img alt="MIT License" src="https://img.shields.io/badge/license-MIT-green?style=flat-square">
</p>

---

## English

### What it is

**iPhone Foobar USB Library** mounts an iPhone foobar2000 music folder on the
macOS desktop over USB, then generates a ready-to-open local M3U playlist from
the same library.

Apple does not expose the root of the iOS Files app as a USB disk. Finder File
Sharing can copy files for supported apps, but it does not provide a stable
filesystem path for Mac applications. Large libraries are also slow to add to
desktop foobar2000 by dragging several folders, because the player first has to
discover every file.

This project closes both gaps while keeping the iPhone as the only persistent
source of truth.

### One product, two capabilities

| Capability | User outcome |
| --- | --- |
| **USB library mount** | Read and write the iPhone copy from Finder and Mac apps without iCloud, LAN transfer, or macFUSE. |
| **Playlist accelerator** | Enumerate the same iPhone library directly over USB and generate `Alltracks.m3u` without dragging folders into foobar2000. |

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
players may still create temporary read caches, and Finder may write
`.DS_Store`, as with other remote volumes.

### Requirements

- macOS 11 or later
- Python 3.9 or later (Apple Command Line Tools Python is sufficient)
- Homebrew
- An unlocked, trusted iPhone connected by USB
- An iOS app with both `UIFileSharingEnabled` and
  `LSSupportsOpeningDocumentsInPlace`

The defaults target foobar2000 mobile:

- Bundle ID: `com.foobar2000.mobile`
- Shared path: `/Documents/Music`

Other Files-visible apps work when these values are changed in `config.env`.

### Quick start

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

### Generate the local Alltracks playlist

After mounting, run:

```bash
RUNTIME="$HOME/Library/Application Support/iPhoneFilesUSBMount"
python3 "$RUNTIME/build_m3u.py" \
  --mount-point "$HOME/Desktop/iPhone Music" \
  --output "$HOME/Documents/Alltracks.m3u"
open -a foobar2000 "$HOME/Documents/Alltracks.m3u"
```

The generator walks the iPhone library through AFC, filters common audio
formats, ignores hidden and non-audio files, writes a duplicate-free UTF-8 M3U
atomically, and never copies the audio files.

Opening a playlist may still make the player read tags and durations from each
track. foobar2000 2.26.1 and later include an upstream fix for unnecessarily
slow M3U chapter scanning, so current versions are strongly recommended.

### Configuration

The installer creates:

`~/Library/Application Support/iPhoneFilesUSBMount/config.env`

```bash
IPHONE_APP_ID="com.foobar2000.mobile"
IPHONE_ROOT="/Documents/Music"
BRIDGE_PORT="19876"
MOUNT_NAME="iPhone Music"
IPHONE_UDID=""
```

Run `install.command` again after changing source code. Existing configuration
is preserved.

### Boundaries

- This cannot mount arbitrary `Files > On My iPhone` storage. The folder must
  be inside an app that exposes its Documents container through File Sharing.
- WebDAV is hard-limited to loopback (`127.0.0.1`, `::1`, or `localhost`) and
  is never exposed to the LAN.
- No kernel or system extension is installed; reduced startup security is not
  required.
- Disconnect with `stop.command` before unplugging the iPhone.

### Documentation

| Topic | English | 中文 |
| --- | --- | --- |
| Product overview | [Product](docs/product.md) | [产品说明](docs/product.zh-CN.md) |
| Architecture | [Architecture](docs/architecture.md) | [架构与数据流](docs/architecture.zh-CN.md) |
| Privacy and security | [Privacy](docs/privacy.md) | [隐私与安全](docs/privacy.zh-CN.md) |
| Troubleshooting | [Troubleshooting](docs/troubleshooting.md) | [故障排查](docs/troubleshooting.zh-CN.md) |

### Uninstall

```bash
./scripts/uninstall.command
```

This removes the per-user LaunchAgent and runtime. Homebrew packages are left
installed because other software may use them.

---

## 中文

### 它是什么

**iPhone Foobar USB Library** 通过 USB 将 iPhone foobar2000 的音乐目录挂载
到 macOS 桌面，并从同一份音乐库快速生成可直接打开的本机 M3U 播放列表。

Apple 不会把 iOS“文件”App 根目录作为 USB 磁盘开放。访达的“文件共享”可以为
支持的 App 复制文件，却不能为 Mac 应用提供稳定的文件系统路径。把多个大型目录
拖进桌面版 foobar2000 时，播放器还要先逐层发现所有文件，首次导入会很慢。

这个项目把两个问题放在同一个产品里解决，同时让 iPhone 始终保持唯一的持久文件
副本。

### 一个产品，两项能力

| 能力 | 用户结果 |
| --- | --- |
| **USB 音乐库挂载** | 不用 iCloud、局域网传输或 macFUSE，Finder 和 Mac 应用直接读写 iPhone 上的副本。 |
| **播放列表加速** | 通过 USB 直接枚举同一音乐库，生成 `Alltracks.m3u`，不再把多个目录逐个拖进 foobar2000。 |

```mermaid
flowchart LR
    F[文件 App<br/>foobar2000 / Music] -->|USB House Arrest + AFC| B[本机桥接]
    B -->|仅 127.0.0.1 WebDAV| M[桌面挂载卷]
    M --> P[Mac foobar2000 / 访达]
    F -->|快速目录枚举| I[M3U 索引器]
    I --> L[本机 Alltracks.m3u]
    L --> P
```

音乐只有一份持久副本，位于 iPhone。与其他远程卷相同，macOS 和播放器仍可能产生
临时读取缓存，访达也可能写入 `.DS_Store`。

### 使用要求

- macOS 11 或更高版本
- Python 3.9 或更高版本（Apple Command Line Tools 自带 Python 即可）
- Homebrew
- 使用 USB 连接、已解锁并信任当前 Mac 的 iPhone
- 同时开启 `UIFileSharingEnabled` 与
  `LSSupportsOpeningDocumentsInPlace` 的 iOS App

默认配置面向 foobar2000 mobile：

- Bundle ID：`com.foobar2000.mobile`
- 共享路径：`/Documents/Music`

其他能在“文件”App中显示且支持文件共享的 App，也可以通过修改 `config.env` 使用。

### 快速开始

```bash
brew install libimobiledevice ideviceinstaller
git clone https://github.com/cyberflax2020/iphone-foobar-usb-library.git
cd iphone-foobar-usb-library
./scripts/install.command
./scripts/start.command
```

默认挂载位置为 `~/Desktop/iPhone Music`。

拔掉数据线前请执行：

```bash
./scripts/stop.command
```

### 生成本机 Alltracks 播放列表

挂载完成后执行：

```bash
RUNTIME="$HOME/Library/Application Support/iPhoneFilesUSBMount"
python3 "$RUNTIME/build_m3u.py" \
  --mount-point "$HOME/Desktop/iPhone Music" \
  --output "$HOME/Documents/Alltracks.m3u"
open -a foobar2000 "$HOME/Documents/Alltracks.m3u"
```

生成器通过 AFC 直接遍历 iPhone 音乐库，只收录常见音频格式，跳过隐藏文件和非音频
文件，去重排序后以 UTF-8 原子写入 M3U；整个过程不会复制音乐文件。

打开播放列表后，播放器仍可能逐首读取标签和时长。foobar2000 2.26.1 及以上版本已
修复不必要的慢速 M3U 章节扫描，建议使用当前版本。

### 配置

安装器会创建：

`~/Library/Application Support/iPhoneFilesUSBMount/config.env`

```bash
IPHONE_APP_ID="com.foobar2000.mobile"
IPHONE_ROOT="/Documents/Music"
BRIDGE_PORT="19876"
MOUNT_NAME="iPhone Music"
IPHONE_UDID=""
```

源代码更新后可重新运行 `install.command`；已有配置会被保留。

### 能力边界

- 不能挂载任意的“文件 > 我的 iPhone”目录。目标文件夹必须位于主动开放 Documents
  文件共享的 App 内。
- WebDAV 在代码中被限制为回环地址（`127.0.0.1`、`::1` 或 `localhost`），不会
  暴露到局域网。
- 不安装内核扩展或系统扩展，不需要降低启动安全性。
- 拔掉 iPhone 前必须先运行 `stop.command`。

### 文档

| 主题 | 中文 | English |
| --- | --- | --- |
| 产品说明 | [产品说明](docs/product.zh-CN.md) | [Product](docs/product.md) |
| 架构 | [架构与数据流](docs/architecture.zh-CN.md) | [Architecture](docs/architecture.md) |
| 隐私安全 | [隐私与安全](docs/privacy.zh-CN.md) | [Privacy](docs/privacy.md) |
| 故障排查 | [故障排查](docs/troubleshooting.zh-CN.md) | [Troubleshooting](docs/troubleshooting.md) |

### 卸载

```bash
./scripts/uninstall.command
```

该命令会删除当前用户的 LaunchAgent 与运行时。Homebrew 依赖会被保留，避免影响其他
软件。

---

## License · 许可

[MIT](LICENSE). This project is not affiliated with Apple or foobar2000.
[MIT](LICENSE)。本项目与 Apple、foobar2000 官方无关联。

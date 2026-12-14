# 架构与数据流

## 组件

| 组件 | 职责 |
| --- | --- |
| `iphone_afc.py` | 对 libimobiledevice House Arrest 与 AFC API 的最小 ctypes 绑定。 |
| `webdav_bridge.py` | 把配置的 iPhone 目录映射为仅本机回环可见的 WebDAV 服务。 |
| `mount_webdav` | macOS 内置客户端，把 WebDAV 呈现为普通文件系统路径。 |
| LaunchAgent | 在启动终端退出后维持用户态桥接进程。 |
| `build_m3u.py` | 通过 AFC 枚举音频文件并原子写入本机 M3U。 |

## 挂载链路

```mermaid
sequenceDiagram
    participant U as 用户
    participant L as LaunchAgent
    participant H as House Arrest / AFC
    participant W as 本机 WebDAV
    participant M as macOS mount_webdav
    participant I as iPhone App Documents

    U->>L: start.command
    L->>H: VendDocuments(Bundle ID)
    H->>I: 把访问限制到 App 容器
    L->>W: 监听 127.0.0.1
    U->>M: 挂载本机 WebDAV URL
    M->>W: PROPFIND / GET / Range / PUT
    W->>H: AFC stat / list / read / write
    H->>I: 在原始文件上执行操作
```

WebDAV 服务是多线程的，而原生 AFC 客户端被视为单一有序传输，因此 AFC 连接通过
可重入锁串行化。

## 播放列表链路

播放列表生成器打开独立 House Arrest 连接，遍历源目录、按扩展名过滤，然后把每个
AFC 路径转换为桌面挂载点下的绝对路径。该过程不读取音频内容。

输出先写入 `<target>.tmp`，刷新并 `fsync` 后，再原子替换目标文件。即使生成中断，
也不会留下半份播放列表。

## 为什么选择 WebDAV

macOS 自带 WebDAV 文件系统客户端，因此无需第三方文件系统或内核扩展。这对无法降低
启动安全级别的受管 Mac 尤其重要。网络协议只在回环接口上使用；与 iPhone 的通信仍
通过 usbmuxd/libimobiledevice 走 USB。

## 文件系统语义

支持 OPTIONS、PROPFIND、HEAD、GET、范围 GET、PUT、MKCOL、DELETE、MOVE、LOCK
和 UNLOCK。配置的根目录本身不能通过桥接删除或移动。

[English version](architecture.md)

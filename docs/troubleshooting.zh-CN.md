# 故障排查

## 检测不到 iPhone

1. 使用支持数据传输的 USB 线。
2. 解锁 iPhone。
3. 如有提示，点击“信任此电脑”。
4. 运行 `idevice_id -l` 和 `idevicepair validate` 检查。

## 枚举 App 时出现 `Permission denied (10)`

确认 App 同时声明 `UIFileSharingEnabled` 与
`LSSupportsOpeningDocumentsInPlace`。在手机上打开一次该 App，保持解锁，重新连接
USB 后重试。

House Arrest 根目录可能是 App 容器，而不是 Documents 目录。foobar2000 mobile 的
常见音乐路径是 `/Documents/Music`，不是 `/Music`。

## 终端中能启动，但后台进程退出

macOS 隐私控制可能阻止 LaunchAgent 从 Desktop 或 Documents 运行代码。
`install.command` 会把运行时复制到
`~/Library/Application Support/iPhoneFilesUSBMount`，以避开该限制。

检查：

```bash
cat "$HOME/Library/Application Support/iPhoneFilesUSBMount/bridge.log"
launchctl print "gui/$(id -u)/com.local.iphone-files-usb-mount"
```

## Finder 很慢或读取大量文件

Finder 和 Quick Look 可能请求元数据或预览；播放器也可能为每条 M3U 记录读取标签和
时长。桥接会从手机流式返回这些请求，因此首次访问比本机 SSD 慢。

建议使用当前版本 foobar2000。2.26.1 及以上版本已改善慢速 M3U 章节扫描。

## 拔线后出现失效挂载

重新连接手机后运行 `scripts/stop.command`。以后请始终先停止再拔线。必要时可用
`umount` 推出配置中的精确挂载路径。

[English version](troubleshooting.md)

# 隐私与安全

## 数据处理

- 除非用户主动复制，音乐始终保留在 iPhone。
- 项目不包含分析、遥测、更新服务或远程 API。
- WebDAV 在代码中被限制为回环地址。
- 生成的 M3U 含有本机挂载路径，不应提交到仓库。
- 运行日志位于当前用户的 Application Support 目录。

macOS、Finder、Quick Look 和媒体播放器在读取远程文件时可能产生临时缓存。Finder
还可能向可写挂载目录写入 `.DS_Store`。选择读写访问时应考虑这些系统行为。

## 敏感本机配置

`config.env` 可能包含 iPhone UDID。它以 `0600` 权限安装在仓库外，并被 Git 忽略。
公开问题报告前，请检查运行日志和播放列表中的路径及文件名。

## 信任边界

House Arrest 只允许访问主动开启 iOS 文件共享的 App。本项目不会绕过 iOS 沙盒，也
不能访问任意“文件”App 位置。

## 网络边界

`webdav_bridge.py` 拒绝非回环监听地址。在增加身份认证、传输安全和威胁模型之前，
不应移除该限制。

[English version](privacy.md)

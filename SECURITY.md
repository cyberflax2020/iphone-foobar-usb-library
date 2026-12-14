# Security policy

Please report vulnerabilities privately through GitHub's security advisory
feature rather than a public issue.

The supported security model assumes:

- WebDAV remains bound to loopback only;
- the Mac user account is trusted;
- the connected iPhone has already trusted the Mac;
- access stays within an iOS File Sharing-enabled app container.

Requests to expose the bridge to a LAN are out of scope until authentication
and transport security are implemented.

## 中文

请通过 GitHub Security Advisory 私下报告安全问题，不要直接创建公开 Issue。

支持的安全模型假设：

- WebDAV 始终只绑定回环地址；
- 当前 Mac 用户账号可信；
- 已连接的 iPhone 已信任当前 Mac；
- 访问始终限制在开启 iOS 文件共享的 App 容器内。

在实现身份认证与传输安全之前，把桥接暴露到局域网不属于支持范围。

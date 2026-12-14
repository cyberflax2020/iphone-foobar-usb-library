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

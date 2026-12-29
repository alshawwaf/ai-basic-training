# CVE-2021-26855 — ProxyLogon

**CVSS:** 9.8 | **Severity:** Critical | **Disclosed:** 2021-03-02

## Summary
ProxyLogon is a server-side request forgery (SSRF) vulnerability in Microsoft Exchange Server's Client Access Service (CAS). An unauthenticated attacker sends a specially crafted HTTP request to the Exchange server, which the CAS proxy forwards to an arbitrary internal URL. This SSRF is chained with CVE-2021-27065 (arbitrary file write) to drop a webshell, granting persistent remote code execution. The vulnerability was exploited in the wild by the HAFNIUM threat group before patches were available.

## Affected Products
- Microsoft Exchange Server 2013 (CU 23 and earlier)
- Microsoft Exchange Server 2016 (CU 19, CU 18 and earlier)
- Microsoft Exchange Server 2019 (CU 8, CU 7 and earlier)
- Exchange Online (Microsoft 365) was NOT affected

## Attack Vector
The attacker requests a static file that needs no login, such as `/ecp/main.css` or `/ecp/<letter>.js`, with a crafted `X-BEResource` cookie (`X-AnonResource-Backend` under `/owa/auth/`). This cookie sets the backend URL that the CAS proxy calls, and the proxy authenticates to the backend with the Exchange server's own machine account. The attacker uses this to open an Exchange Control Panel (ECP) session with SYSTEM rights, then calls `/ecp/DDI/DDIService.svc/SetObject` and exploits CVE-2021-27065 to write a webshell (typically `aspx`) to an accessible directory such as `C:\inetpub\wwwroot\aspnet_client\`. From the webshell, the attacker executes arbitrary operating system commands.

## Detection
- Search the Exchange HttpProxy logs (`%PROGRAMFILES%\Microsoft\Exchange Server\V15\Logging\HttpProxy`) for an empty `AuthenticatedUser` with an `AnchorMailbox` like `ServerInfo~*/*`, and IIS logs for POST requests to static files under `/ecp/` and `/owa/auth/` or to `/ecp/DDI/DDIService.svc`
- Search for unexpected `.aspx` files in `C:\inetpub\wwwroot\aspnet_client\`, `C:\Program Files\Microsoft\Exchange Server\V15\FrontEnd\HttpProxy\owa\auth\`
- Use Microsoft's EOMT (Exchange On-premises Mitigation Tool) or the Test-ProxyLogon.ps1 script
- EDR: `w3wp.exe` spawning `cmd.exe` or `powershell.exe`

## Remediation
- **Patch:** Install Exchange Server March 2021 Security Update (KB5000871 for Exchange 2016 CU 19, KB5000871 for Exchange 2019 CU 8)
- **Workaround:** Run EOMT, which adds IIS URL Rewrite rules that abort requests with an `X-AnonResource-Backend` cookie or a malicious `X-BEResource` cookie; restrict external access to ECP/OWA if feasible

## MITRE ATT&CK
- T1190 — Exploit Public-Facing Application
- T1505.003 — Server Software Component: Web Shell
- T1078.003 — Valid Accounts: Local Accounts (post-exploitation)

## References
- [CVE-2021-26855 (nvd.nist.gov)](https://nvd.nist.gov/vuln/detail/CVE-2021-26855)
- [CVE-2021-26855 (msrc.microsoft.com)](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2021-26855)
- [HAFNIUM targeting Exchange Servers (microsoft.com)](https://www.microsoft.com/en-us/security/blog/2021/03/02/hafnium-targeting-exchange-servers/)
- [ProxyLogon, a new attack surface on Exchange (devco.re)](https://devco.re/blog/2021/08/06/a-new-attack-surface-on-MS-exchange-part-1-ProxyLogon/)

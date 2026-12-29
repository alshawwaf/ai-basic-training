# CVE-2023-23397 — Outlook NTLM Relay Elevation of Privilege

**CVSS:** 9.8 | **Severity:** Critical | **Disclosed:** 2023-03-14

## Summary
CVE-2023-23397 is a critical elevation of privilege vulnerability in Microsoft Outlook for Windows. A specially crafted email with a malicious `PidLidReminderFileParameter` property causes Outlook to initiate an NTLM authentication handshake to an attacker-controlled SMB server when the reminder fires. This requires zero user interaction beyond receiving the email. The captured Net-NTLMv2 hash can be relayed to other services for authentication or cracked offline.

## Affected Products
- Microsoft Outlook 2013 (all editions)
- Microsoft Outlook 2016 (all editions)
- Microsoft Outlook for Microsoft 365 (Windows desktop client)
- Microsoft Outlook 2019 and Office LTSC 2021 (all editions)
- Outlook on the Web and Outlook for macOS/iOS/Android are NOT affected

## Attack Vector
The attacker sends a mail, calendar or task item containing a `PidLidReminderFileParameter` extended MAPI property set to a UNC path (e.g., `\\attacker-server\share`). When Outlook processes the reminder, it connects to the UNC path via SMB, automatically sending the victim's Net-NTLMv2 credential hash. No user action is needed beyond the email arriving in the inbox. The attacker can relay the hash to authenticate against Exchange, LDAP, or other NTLM-accepting services, or crack it offline using tools like Hashcat.

## Detection
- Search Exchange mailboxes for items whose `PidLidReminderFileParameter` holds a UNC path. Microsoft's audit script `CVE-2023-23397.ps1` did this until it was removed from CSS-Exchange in September 2026; [v26.09.08.1714 (github.com)](https://github.com/microsoft/CSS-Exchange/releases/tag/v26.09.08.1714) is the last release that contains it
- Monitor outbound SMB traffic (port 445) from workstations to external or unexpected IP addresses
- EDR: detect `OUTLOOK.EXE` initiating connections to non-internal SMB destinations
- Windows event log `Microsoft-Windows-SMBClient/Connectivity` (Event IDs 30800, 30803, 30804, 30806, 31001): failed SMB connections to unexpected server names

## Remediation
- **Patch:** Install the March 2023 Patch Tuesday update for Outlook (KB5002254 for Outlook 2016, or the Microsoft 365 Apps update)
- **Workaround:** Block outbound SMB (TCP 445) at the perimeter firewall; add users to the Protected Users security group (prevents NTLM authentication)

## MITRE ATT&CK
- T1187 — Forced Authentication
- T1557.001 — Adversary-in-the-Middle: Name Resolution Poisoning and SMB Relay
- T1078 — Valid Accounts (via relayed credentials)

## References
- [CVE-2023-23397 (nvd.nist.gov)](https://nvd.nist.gov/vuln/detail/CVE-2023-23397)
- [CVE-2023-23397 (msrc.microsoft.com)](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2023-23397)
- [Investigating attacks using CVE-2023-23397 (microsoft.com)](https://www.microsoft.com/en-us/security/blog/2023/03/24/guidance-for-investigating-attacks-using-cve-2023-23397/)

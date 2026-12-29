# APT29 (Cozy Bear, Nobelium, Midnight Blizzard, The Dukes)

**Attribution:** Russia / SVR (Foreign Intelligence Service) | **Active Since:** 2008 | **Motivation:** Espionage

## Overview
APT29 is a sophisticated cyber-espionage group attributed to Russia's Foreign Intelligence Service (SVR). The group targets government networks, think tanks, and technology companies across NATO member states, prioritising long-term stealth over rapid exploitation. APT29 is distinguished by its operational discipline, minimal tooling reuse, and patience in maintaining persistent access for months or years before acting on objectives.

## Known Campaigns
- **SolarWinds supply chain compromise (2020):** Trojanised the Orion software update (SUNBURST backdoor). Approximately 18,000 organisations downloaded it; the attackers went further into nine US federal agencies and about 100 companies, including US Treasury, DHS, and FireEye.
- **COVID-19 vaccine research targeting (2020):** Targeted pharmaceutical companies and research institutions in the US, UK, and Canada developing COVID-19 vaccines, using custom malware (WellMess, WellMail).
- **Microsoft 365 and Microsoft Entra ID (then Azure AD) abuse (2021-2024):** Leveraged OAuth application permissions, tenant-to-tenant compromise, and stolen authentication tokens to access email and cloud resources of government agencies and Microsoft corporate systems.
- **European diplomatic institution targeting (2023):** Spear-phished diplomats using fake embassy event invitations delivering ROOTSAW/EnvyScout HTML smuggling payloads.

## TTPs (MITRE ATT&CK)
| Tactic | Technique | Description |
|--------|-----------|-------------|
| Initial Access | T1195.002 Compromise Software Supply Chain | Trojanised trusted vendor software updates |
| Persistence | T1098.002 Additional Email Delegate Permissions | Granted OAuth app permissions (Mail.Read) for persistent mailbox access |
| Stealth (formerly Defense Evasion) | T1027.006 HTML Smuggling | Delivered payloads via embedded encoded blobs in HTML attachments |
| Credential Access | T1528 Steal Application Access Token | Used stolen tokens to open accounts without a password |
| Credential Access | T1606.002 SAML Tokens | Forged SAML tokens with stolen signing certificates (Golden SAML) |
| Lateral Movement | T1021.007 Cloud Services | Moved from on-premises networks into Microsoft 365 with synchronised privileged accounts |
| Collection | T1114.002 Remote Email Collection | Collected targeted mailboxes through Exchange Web Services (EWS) |

## Tools and Malware
- **SUNBURST** — Backdoor implanted in SolarWinds Orion DLL, used DNS beaconing for C2
- **TEARDROP / Raindrop** — Loaders deploying Cobalt Strike beacons (TEARDROP runs only in memory)
- **WellMess / WellMail** — Custom Go/Dotnet RATs used in vaccine research targeting
- **EnvyScout (ROOTSAW)** — HTML smuggling dropper delivered via spear-phishing
- **MagicWeb** — Malicious DLL replacing a legitimate one on an Active Directory Federation Services (AD FS) server for persistent authentication manipulation
- **Brute Ratel C4** — Commercial adversary-simulation framework used as Cobalt Strike alternative

## Detection Opportunities
- Monitor Microsoft Entra ID audit logs for anomalous OAuth application permission grants (Application.ReadWrite.All, Mail.Read)
- Alert on SAML token anomalies: token lifetimes exceeding policy, tokens issued by unexpected identity providers, or claims mismatch
- Inspect outbound DNS for high-entropy subdomain queries consistent with DNS-based C2 beaconing patterns
- Detect HTML smuggling by scanning inbound email attachments for JavaScript blob construction and Base64-encoded executables
- Monitor Exchange Web Services and Microsoft Graph API calls for bulk mailbox access originating from unexpected service principals or IP ranges
- Baseline legitimate SolarWinds Orion network behaviour and alert on new external connections from Orion servers

# LockBit (LockBit 2.0, LockBit 3.0 / LockBit Black, LockBit Green)

**Attribution:** Ransomware-as-a-Service (RaaS), Russian-speaking administrators, global affiliate network | **Active Since:** 2019 | **Motivation:** Financial (Extortion)

## Overview
LockBit is a Ransomware-as-a-Service operation that was the most deployed ransomware variant globally in 2022 and stayed prolific in 2023. The operation runs an affiliate model where the core developers provide the ransomware payload, leak site infrastructure, and negotiation services in exchange for a percentage of ransom payments (typically 20%). LockBit distinguished itself through fast encryption speeds, a public-facing administrator ("LockBitSupp"), and a bug bounty programme for its malware. In February 2024, Operation Cronos disrupted LockBit infrastructure, though the group attempted to reconstitute operations and announced LockBit 5.0 in September 2025.

## Known Campaigns
- **LockBit 2.0 expansion (2021-2022):** Introduced StealBit automated data exfiltration and aggressive affiliate recruitment, becoming the most prolific ransomware operation by victim count.
- **LockBit 3.0 / LockBit Black (2022):** Released rebuilt ransomware incorporating anti-analysis techniques borrowed from BlackMatter, along with the first ransomware bug bounty programme.
- **Royal Mail attack (January 2023):** Disrupted UK Royal Mail international shipping operations for weeks, demanding $80 million ransom.
- **Operation Cronos takedown (February 2024):** Law enforcement coalition led by the UK NCA and FBI seized LockBit infrastructure, obtained over 1,000 decryption keys (over 7,000 by June 2024), and unmasked affiliates. In May 2024 they [named the administrator (nationalcrimeagency.gov.uk)](https://www.nationalcrimeagency.gov.uk/news/lockbit-leader-unmasked-and-sanctioned), Dmitry Khoroshev (LockBitSupp), who was sanctioned and indicted.

## TTPs (MITRE ATT&CK)
| Tactic | Technique | Description |
|--------|-----------|-------------|
| Initial Access | T1133 External Remote Services | Affiliates commonly exploit exposed RDP, VPN (Citrix, Fortinet), and other remote access services |
| Execution | T1059.001 PowerShell | A PowerShell command forces a Group Policy update on every computer in the domain, which spreads the ransomware |
| Persistence | T1136 Create Account | LockBit 2.0 creates accounts with simple names such as "a" for later access |
| Defense Impairment | T1685 Disable or Modify Tools (formerly T1562.001) | Terminates EDR processes, disables Windows Defender, and uses BYOVD (Bring Your Own Vulnerable Driver) to kill security software |
| Exfiltration | T1567.002 Exfiltration to Cloud Storage | Rclone, FreeFileSync and MEGA copy stolen data to the cloud before encryption begins; the group's own StealBit tool sends it to LockBit |
| Impact | T1486 Data Encrypted for Impact | Fast multi-threaded encryption with AES-256, ChaCha20 or RSA-2048 (3.0); 2.0 encrypts only 4 KB of each file for speed |

## Tools and Malware
- **LockBit 3.0 (LockBit Black)** — Primary ransomware payload with anti-debugging, code obfuscation, and self-spreading via SMB and Group Policy
- **StealBit** — Custom data exfiltration tool that automatically uploads stolen files before encryption
- **Cobalt Strike** — Heavily used by affiliates for post-exploitation, lateral movement, and C2
- **Mimikatz** — Credential dumping for privilege escalation and lateral movement
- **PsExec / WMIC** — Lateral deployment of ransomware across domain-joined systems
- **Process Hacker / Defender Control** — Security tool disablement utilities

## Detection Opportunities
- Monitor for Group Policy Object (GPO) modifications that deploy scripts or scheduled tasks to domain-joined endpoints (common LockBit propagation method)
- Alert on volume shadow copy deletion commands: `vssadmin delete shadows /all /quiet` and `wmic shadowcopy delete`; LockBit 3.0 deletes `Win32_ShadowCopy` objects through WMI instead
- Detect BYOVD attacks by monitoring driver loads for known vulnerable drivers (e.g., the Process Explorer driver, abused by the Backstab tool)
- Flag high-volume file rename operations to `.lockbit` (LockBit 2.0) or to one random extension (3.0 and later), or creation of the ransom note (`Restore-My-Files.txt` for 2.0, `<ID>.README.txt` for 3.0) across multiple directories simultaneously
- Monitor for StealBit indicators: rapid sequential file reads followed by large outbound data transfers to uncommon destinations
- Implement canary files in network shares; alert when these files are accessed or modified, indicating ransomware traversal

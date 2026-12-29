# APT28 (Fancy Bear, Sofacy, Strontium, Forest Blizzard, Sednit)

**Attribution:** Russia / GRU Unit 26165 (85th Main Special Service Centre) | **Active Since:** 2004 | **Motivation:** Espionage, Information Operations, Destructive Attacks

## Overview
APT28 is a cyber-espionage and information operations group attributed to Russia's GRU military intelligence Unit 26165. Unlike the more stealthy SVR-linked APT29, APT28 conducts higher-tempo operations combining espionage with hack-and-leak campaigns designed to influence geopolitical outcomes. The group is prolific in credential harvesting at scale and has repeatedly targeted military, government, media, and sporting organisations worldwide.

## Known Campaigns
- **Democratic National Committee (DNC) hack (2016):** Compromised DNC networks and exfiltrated emails subsequently leaked via DCLeaks and WikiLeaks to influence the US presidential election.
- **Anti-doping and sporting bodies (2016-2018):** Broke into anti-doping agencies and other sporting organisations and leaked athletes' medical records ([indictment (justice.gov)](https://www.justice.gov/archives/opa/pr/us-charges-russian-gru-officers-international-hacking-and-related-influence-and)). The Olympic Destroyer wiper used against the 2018 Winter Olympics is not APT28: the UK attributes it to Sandworm, GRU Unit 74455 ([statement (gov.uk)](https://www.gov.uk/government/news/uk-exposes-series-of-russian-cyber-attacks-against-olympic-and-paralympic-games)).
- **Credential phishing campaigns (2015-ongoing):** Operated large-scale OAuth phishing and credential-harvesting infrastructure targeting government and military personnel across NATO and Ukraine.
- **Routers and Outlook (2021-2024):** Exploited CVE-2017-6742 in Cisco routers in 2021 (Jaguar Tooth malware), used the Outlook client flaw CVE-2023-23397 from 2022 to steal NTLM hashes, and ran credential theft tools on compromised Ubiquiti EdgeRouters.

## TTPs (MITRE ATT&CK)
| Tactic | Technique | Description |
|--------|-----------|-------------|
| Reconnaissance | T1598.003 Spearphishing Link | Credential-harvesting pages mimicking OAuth consent or webmail login portals |
| Initial Access | T1190 Exploit Public-Facing Application | Exploited Exchange Server (CVE-2020-0688, CVE-2020-17144) and Cisco routers (CVE-2017-6742) |
| Persistence | T1137.002 Office Test | Added the Office Test registry key, which makes Office load a chosen DLL at start-up |
| Stealth (formerly Defense Evasion) | T1036.005 Match Legitimate Resource Name or Location | Renamed a web shell to look like a genuine Outlook Web Access page |
| Credential Access | T1110.003 Password Spraying | Sprayed passwords slowly, over days or weeks, through Tor and commercial VPN services |
| Exfiltration | T1048.002 Exfiltration Over Asymmetric Encrypted Non-C2 Protocol | Staged archives on a victim's Outlook Web Access server and downloaded them over HTTPS |

## Tools and Malware
- **X-Agent (CHOPSTICK)** — Cross-platform modular implant (Windows, Linux, iOS, Android) with keylogging, file collection, and remote shell capabilities
- **X-Tunnel** — Network tunnelling tool used to relay traffic from isolated networks through compromised hosts
- **Responder** — NTLM hash capture tool used alongside CVE-2023-23397 exploitation
- **Jaguar Tooth** — Non-persistent malware for Cisco IOS routers that collects device information and opens a backdoor without authentication
- **GooseEgg** — Post-exploitation tool exploiting Windows Print Spooler (CVE-2022-38028) for privilege escalation
- **Headlace** — Backdoor deployed via phishing using legitimate services as C2 infrastructure

## Detection Opportunities
- Monitor for Outlook NTLM authentication to external attacker-controlled SMB servers triggered by calendar invitations (CVE-2023-23397 indicator)
- Detect creation of the registry key `HKCU\Software\Microsoft\Office test\Special\Perf`, which does not exist by default
- Alert on OAuth consent grants to unfamiliar applications requesting Mail.Read or Files.ReadWrite permissions
- Inspect edge device configurations (Cisco, Ubiquiti) for unexpected SNMP community strings, GRE tunnels, or modified firmware images
- Baseline authentication patterns and flag impossible-travel logins to webmail or VPN portals
- Hunt for GooseEgg artefacts: a changed copy of `MPDW-Constraints.js`, new driver folders under `C:\ProgramData`, and DLL names containing `wayzgoose`

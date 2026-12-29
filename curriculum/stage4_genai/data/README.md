# Security Document Corpus

Short security documents to use as a knowledge base for search and RAG. They vary in format and length on purpose, so retrieval has something realistic to work with.

**31 documents**, used with [Lesson 4.4, lab 3](../04_rag/3_rag_pipeline/handson.md), the capstone and the demo kit.

---

## Document inventory

### Check Point products (6)

| Document | What it covers |
|:--|:--|
| [Check Point AI Agent Security](cp_ai_agent_security.md) | Agent loop, key capabilities and threats for autonomous agents |
| [Check Point AI Guardrails](cp_ai_guardrails.md) | Architecture, detection methods and threat categories |
| [Check Point Infinity Platform](cp_infinity_platform.md) | Platform pillars, management layer and ThreatCloud AI |
| [Check Point MCP and Agentic AI Architecture](cp_mcp_agentic_architecture.md) | What MCP is and what the Check Point MCP servers cover |
| [Check Point ThreatCloud AI](cp_threatcloud_ai.md) | Data sources, machine learning models and outputs |
| [Check Point Workforce AI Security](cp_workforce_ai_security.md) | Capabilities, the six policy actions and use cases |

### CVE advisories (10)

| CVE | Vulnerability | CVSS |
|:--|:--|:--|
| [CVE-2020-1472](cve_2020_1472_zerologon.md) | Netlogon privilege escalation | 10.0 |
| [CVE-2021-26855](cve_2021_26855_proxylogon.md) | Exchange Server SSRF to RCE | 9.8 |
| [CVE-2021-34473](cve_2021_34473_proxyshell.md) | Exchange ProxyShell chain | 9.8 |
| [CVE-2021-34527](cve_2021_34527_printnightmare.md) | Print Spooler RCE | 8.8 |
| [CVE-2021-44228](cve_2021_44228_log4shell.md) | Log4j JNDI injection | 10.0 |
| [CVE-2022-30190](cve_2022_30190_follina.md) | MSDT RCE via Word documents | 7.8 |
| [CVE-2023-23397](cve_2023_23397_outlook_elevation.md) | Outlook NTLM relay | 9.8 |
| [CVE-2023-34362](cve_2023_34362_moveit.md) | MOVEit Transfer SQL injection | 9.8 |
| [CVE-2023-44487](cve_2023_44487_http2_rapid_reset.md) | HTTP/2 stream reset DDoS | 7.5 |
| [CVE-2024-3094](cve_2024_3094_xz_backdoor.md) | XZ Utils supply chain backdoor | 10.0 |

### Threat actor profiles (5)

| Group | Attribution | Motivation |
|:--|:--|:--|
| [APT28 / Fancy Bear](threat_actor_apt28_fancy_bear.md) | Russia (GRU) | Espionage |
| [APT29 / Cozy Bear](threat_actor_apt29_cozy_bear.md) | Russia (SVR) | Espionage |
| [Lazarus Group](threat_actor_lazarus_group.md) | North Korea | Financial, espionage |
| [LockBit](threat_actor_lockbit.md) | Criminal (RaaS) | Financial |
| [Scattered Spider](threat_actor_scattered_spider.md) | Criminal | Financial |

### Incident response runbooks (5)

Each runbook has five phases, key metrics and an escalation matrix.

- [Business email compromise](runbook_bec_response.md)
- [Data exfiltration](runbook_data_exfiltration.md)
- [Insider threat](runbook_insider_threat.md)
- [Phishing](runbook_phishing_response.md)
- [Ransomware](runbook_ransomware_response.md)

### Detection engineering guides (5)

Each guide has indicators, detection rules, ATT&CK mapping and response actions.

- [Command and Control channels](detection_c2_communication.md)
- [Credential theft (LSASS, DCSync)](detection_credential_dumping.md)
- [Lateral movement (PsExec, WMI, RDP)](detection_lateral_movement.md)
- [Persistence (tasks, registry, WMI subs)](detection_persistence_mechanisms.md)
- [PowerShell-based attacks](detection_powershell_abuse.md)

---

## How to use

### In Stage 4 exercises

The search and RAG exercises cover several of the same topics. Their lab scripts carry a small built-in knowledge base, so they run without this folder.

To practise at a realistic scale, take your script from [the full RAG pipeline lab](../04_rag/3_rag_pipeline/handson.md) and put this block just above the line `all_chunks, index = build_index(KNOWLEDGE_BASE)`:

```python
from pathlib import Path

folder = Path(__file__).resolve().parents[2] / "data"   # stage4_genai/data
KNOWLEDGE_BASE = {}
for path in sorted(folder.glob("*.md")):
    if path.name != "README.md":                        # this page is not a document
        KNOWLEDGE_BASE[path.stem] = path.read_text(encoding="utf-8")
```

The script then prints `Index built: 376 chunks from 31 documents`, instead of 7 chunks from 6 documents. The number of chunks changes when a document changes.

Search is harder here, because many documents mention the same words. To measure it, add this test at the end of your script. It holds 24 questions, each with the document that should come first:

```python
QUESTIONS = [
    ("How do I detect LSASS credential dumping?", "detection_credential_dumping"),
    ("How can I spot DCSync?", "detection_credential_dumping"),
    ("How do attackers move between machines with PsExec?", "detection_lateral_movement"),
    ("Suspicious encoded PowerShell command", "detection_powershell_abuse"),
    ("Scheduled tasks and registry run keys", "detection_persistence_mechanisms"),
    ("Beaconing to a command and control server", "detection_c2_communication"),
    ("Which group used SolarWinds?", "threat_actor_apt29_cozy_bear"),
    ("Which group attacks help desks with social engineering?", "threat_actor_scattered_spider"),
    ("Who is behind the Sony Pictures attack?", "threat_actor_lazarus_group"),
    ("Which CVE abuses JNDI lookups?", "cve_2021_44228_log4shell"),
    ("How does Zerologon work?", "cve_2020_1472_zerologon"),
    ("What is the backdoor in xz?", "cve_2024_3094_xz_backdoor"),
    ("Denial of service with HTTP/2 stream resets", "cve_2023_44487_http2_rapid_reset"),
    ("Outlook meeting invitation leaks NTLM hash", "cve_2023_23397_outlook_elevation"),
    ("SQL injection in a file transfer product", "cve_2023_34362_moveit"),
    ("Print Spooler vulnerability", "cve_2021_34527_printnightmare"),
    ("Word document runs code through MSDT", "cve_2022_30190_follina"),
    ("What should I do first when ransomware is found?", "runbook_ransomware_response"),
    ("An employee is copying customer files before leaving the company", "runbook_insider_threat"),
    ("Someone asked finance to change the bank account of a supplier by email", "runbook_bec_response"),
    ("Large upload to a cloud storage site at night", "runbook_data_exfiltration"),
    ("A user clicked a link and typed the password", "runbook_phishing_response"),
    ("What policy actions does Workforce AI Security have?", "cp_workforce_ai_security"),
    ("Protect a chatbot from prompt injection", "cp_ai_guardrails"),
]

first = top3 = 0
for question, right in QUESTIONS:
    found = [doc_id for _, doc_id, _ in retrieve(question, all_chunks, index, top_k=3)]
    first += found[0] == right
    top3 += right in found
    if found[0] != right:
        print(f"{question[:55]:<57} {found[0]}")
print(f"Right document first: {first} of {len(QUESTIONS)}, among the first three: {top3}")
```

```text
How do attackers move between machines with PsExec?       threat_actor_lockbit
An employee is copying customer files before leaving th   threat_actor_scattered_spider
Large upload to a cloud storage site at night             runbook_insider_threat
What policy actions does Workforce AI Security have?      cp_infinity_platform
Protect a chatbot from prompt injection                   cp_workforce_ai_security
Right document first: 19 of 24, among the first three: 23
```

The five lines above the result are the misses, with the document that came first instead. Look at two questions and their scores:

- "How does Zerologon work?" finds the right sheet.
- "How do attackers move between machines with PsExec?" should find the lateral movement guide, but the LockBit profile, which names PsExec too, comes first. What would you change: the chunk size, `top_k`, or the text you encode? Change one thing, run the test again and compare the last line.

### In the capstone

Participants are encouraged to **add their own documents** to this folder for their capstone demo. The best demos use content from real customer engagements (sanitised) or the participant's own team runbooks.

### In the demo kit

`ops/demo_kit/demo_assistant.py` loads every `.md` file of this folder at startup, except this README.

---

## Adding your own documents

Drop any `.md` file into this folder. The demo kit and the code above pick up every Markdown file in it. Recommended document types:

- Your team's incident response playbooks
- Threat intelligence reports relevant to your customers
- Internal security advisories or post-mortems
- Vendor-specific detection guides

**Go back**

- [Lesson 4.4: RAG](../04_rag/README.md)
- [Stage 4](../README.md)

# Detection Guide: Credential Dumping

## Overview

Credential dumping is the extraction of authentication material — passwords, hashes, or Kerberos tickets — from operating system memory or storage. Attackers use dumped credentials to escalate privileges and move laterally. Because a single compromised domain admin hash can give an attacker full control of an Active Directory environment, detecting credential dumping early is one of the highest-value activities in a SOC.

## Indicators

| Source | Indicator | Description |
|--------|-----------|-------------|
| Sysmon Event 10 | `TargetImage` ends with `lsass.exe` | Any process opening a handle to LSASS with `PROCESS_VM_READ` access |
| Windows Security 4656/4663 | Object access to `SAM`, `SECURITY`, or `SYSTEM` hives | Registry export of credential stores via `reg save` or `reg export` |
| Windows Security 4662 | `Properties` contains `1131f6ad-9c07-11d1-f79f-00c04fc2dcd2` | DCSync — an account that is not a domain controller using the DS-Replication-Get-Changes-All right |
| Sysmon Event 1 | Process command line contains `sekurlsa`, `lsadump`, or `kerberos::` | Mimikatz module invocation patterns |
| Sysmon Event 7 | Unsigned DLL loaded into LSASS | Credential-stealing SSP injection |

## Detection Rules

The rules use [Sigma (sigmahq.io)](https://sigmahq.io/docs/basics/rules.html) syntax. Only the `detection` and `level` parts are shown; a full rule also needs a `title` and a `logsource`.

**Rule 1 — LSASS handle access from non-system process**

```yaml
detection:
  selection:
    EventID: 10
    TargetImage|endswith: '\lsass.exe'
    GrantedAccess|contains:
      - '0x1010'
      - '0x1410'
      - '0x1438'
  filter_main_system:
    SourceImage|endswith:
      - '\csrss.exe'
      - '\svchost.exe'
      - '\MsMpEng.exe'
  condition: selection and not filter_main_system
level: high
```

**Rule 2 — DCSync replication request from non-DC**

```yaml
detection:
  selection:
    EventID: 4662
    Properties|contains: '1131f6ad-9c07-11d1-f79f-00c04fc2dcd2' # DS-Replication-Get-Changes-All
  filter_main_computer:
    SubjectUserName|endswith: '$' # domain controllers replicate with their computer accounts
  filter_optional_entra:
    SubjectUserName|startswith: 'MSOL_' # Microsoft Entra Connect
  condition: selection and not filter_main_computer and not filter_optional_entra
level: critical
```

**Rule 3 — SAM registry hive export**

```yaml
detection:
  selection:
    EventID: 1
    CommandLine|contains|all:
      - 'reg'
      - 'save'
      - '\sam'
  condition: selection
level: high
```

## MITRE ATT&CK Mapping

| Technique ID | Name |
|-------------|------|
| T1003.001 | OS Credential Dumping: LSASS Memory |
| T1003.002 | OS Credential Dumping: Security Account Manager |
| T1003.006 | OS Credential Dumping: DCSync |

## False Positive Considerations

- Endpoint protection products (EDR, AV) legitimately open handles to LSASS for scanning. Whitelist known security tooling by `SourceImage` path and code-signing certificate.
- [Microsoft Entra Connect (learn.microsoft.com)](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/reference-connect-accounts-permissions) replicates the directory with its own `MSOL_` account. Rule 2 filters it out by prefix; use the exact account name if you can.
- IT administrators running `reg save` during legitimate forensic or migration tasks.

## Response Actions

1. Immediately isolate the source host from the network.
2. Identify the account context — determine which user or service account initiated the dumping.
3. Force a password reset for any accounts whose credentials may have been exposed.
4. If DCSync is confirmed, audit all domain admin and service accounts for unauthorised changes.
5. Preserve memory and disk images for forensic analysis before reimaging.

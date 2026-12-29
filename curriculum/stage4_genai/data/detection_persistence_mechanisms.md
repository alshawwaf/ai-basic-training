# Detection Guide: Persistence Mechanisms

## Overview

Persistence allows an attacker to maintain access to a compromised system across reboots, credential changes, and remediation attempts. Attackers install persistence early in the kill chain to ensure they can return even if their initial access vector is closed. Detecting persistence creation is high-value because it often occurs in a narrow window and leaves durable forensic artefacts.

## Indicators

| Source | Indicator | Description |
|--------|-----------|-------------|
| Sysmon Event 1 | `schtasks.exe /create` with suspicious arguments | Scheduled task creation used to run payloads at logon, startup, or on a timer |
| Sysmon Event 13 | Registry path contains `\CurrentVersion\Run` or `\CurrentVersion\RunOnce` | Registry Run key modification to auto-start a binary on user logon |
| WMI Event (Sysmon 19/20/21) | `CommandLineEventConsumer` created with a `CommandLineTemplate` | WMI event subscription that executes a command when a system event fires |
| Sysmon Event 11 | File created under `\Start Menu\Programs\Startup\` | Executables or scripts dropped into the Startup folder for auto-execution |
| System Event 7045 | New service installed with unusual binary path | Service creation pointing to a non-standard path such as `%TEMP%` or `%APPDATA%` |

## Detection Rules

The rules use [Sigma (sigmahq.io)](https://sigmahq.io/docs/basics/rules.html) syntax. Only the `detection` and `level` parts are shown; a full rule also needs a `title` and a `logsource`.

**Rule 1 — Suspicious scheduled task creation**

```yaml
detection:
  selection_create:
    EventID: 1
    Image|endswith: '\schtasks.exe'
    CommandLine|contains: '/create'
  selection_payload:
    CommandLine|contains:
      - '%APPDATA%'
      - '%TEMP%'
      - '\AppData\' # what cmd.exe expands the variables to
      - '\Temp\'
      - 'powershell'
      - 'cmd.exe /c'
      - 'mshta'
      - 'rundll32'
  condition: all of selection_*
level: high
```

**Rule 2 — Registry Run key modification**

```yaml
detection:
  selection:
    EventID: 13
    TargetObject|contains:
      - '\CurrentVersion\Run\'
      - '\CurrentVersion\RunOnce\'
    Details|contains:
      - 'powershell'
      - 'cmd.exe'
      - 'mshta'
      - 'wscript'
      - '%APPDATA%'
      - '%TEMP%'
  condition: selection
level: high
```

**Rule 3 — WMI event subscription creation**

```yaml
detection:
  selection: # add a filter for the management tools you know
    EventID:
      - 19 # WmiEventFilter
      - 20 # WmiEventConsumer
      - 21 # WmiEventConsumerToFilter
  condition: selection
level: critical
```

## MITRE ATT&CK Mapping

| Technique ID | Name |
|-------------|------|
| T1053.005 | Scheduled Task/Job: Scheduled Task |
| T1547.001 | Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder |
| T1546.003 | Event Triggered Execution: Windows Management Instrumentation Event Subscription |
| T1543.003 | Create or Modify System Process: Windows Service |

## False Positive Considerations

- Software installers and updaters (Chrome, Adobe, Java) routinely create scheduled tasks and Run keys. Whitelist by publisher signature and known installation paths.
- Enterprise management tools (SCCM, GPO, Intune) create WMI subscriptions and scheduled tasks for policy enforcement. Filter by the originating management server or known task names.
- Developers may add startup items during application testing. Baseline typical developer workstation behaviour and alert only on deviations.

## Response Actions

1. Identify the exact persistence artefact — capture the scheduled task XML, registry value, WMI subscription filter/consumer, or service binary path.
2. Determine when the persistence was installed and correlate with other host activity at that timestamp.
3. Remove the persistence mechanism and quarantine the referenced payload binary.
4. Scan the binary hash against threat intelligence feeds and submit to a sandbox.
5. Search all endpoints for the same persistence artefact (task name, registry value, service name) to identify additional compromised hosts.

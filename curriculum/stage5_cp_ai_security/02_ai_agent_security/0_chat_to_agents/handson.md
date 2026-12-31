# Exercise: Rate Three Agents

You get three agents that customers build today. For each one you find the tool that can do the most harm and the control that limits it. You need no lab for this, only a sheet of paper. Plan 15 minutes.

## The three agents

| Agent                      | What it does                                                                | Its tools                                                                                      |
|:---------------------------|:----------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------|
| **A: SOC triage**          | Enriches SIEM alerts, sets the severity, opens tickets, alerts the on-call analyst | SIEM, threat feeds and firewall (read), ticketing (read and write), messaging (write)   |
| **B: Vulnerability scan**  | Scans internal systems, ranks the findings, opens tickets                    | Scanner (execute), asset list, CVE database and configuration (read), ticketing (read and write) |
| **C: Compliance report**   | Collects audit data, compares it with PCI DSS or HIPAA, sends reports        | Logs, identity provider and configuration (read), documents (read and write), email (write)   |

## Step 1: Fill in the table

Imagine that an attacker controls the next decision of the agent. Write one line in each cell.

| Question                                        | Agent A | Agent B | Agent C |
|:------------------------------------------------|:--------|:--------|:--------|
| What is the worst it could do?                  |         |         |         |
| Which single permission makes that possible?    |         |         |         |
| What should it never have access to?            |         |         |         |
| Where must a person approve?                    |         |         |         |

## Step 2: Compare your answers

Other answers can be right too. What counts is that you name a permission, not a feeling.

- **Agent A** can hide an incident: it rates a real attack as low and nobody looks. It can also post log data in a chat. A person confirms before it closes or lowers a critical alert. It never needs write access to the firewall.
- **Agent B** can disturb production, because it executes something. Its results are also a map of your weak spots. A person approves each new address range. It never needs the right to change a system.
- **Agent C** reads the most sensitive data and holds a way out, the email. A person approves each new recipient. It must never write to the logs that it audits.

Many people rate B highest because it "does" something. Agent C deserves the same attention: it can send your data out without changing a single system.

## Step 3: Add a dangerous tool

A customer wants Agent A to quarantine endpoints by itself. Write down four conditions before you say yes. Then compare:

1. It may quarantine workstations alone. Servers need a person.
2. It has a limit, for example five devices an hour, and then it stops.
3. Every quarantine can be undone with one click.
4. Each decision is logged with the text that led to it.

## Talk about it

- Least privilege for a person follows from the role. What does it follow from for an agent?
- Which of your three approval points would the customer switch off first, and what would you answer?

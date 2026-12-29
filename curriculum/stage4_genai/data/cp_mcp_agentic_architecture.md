# Check Point MCP and Agentic AI Architecture

## Overview

Check Point provides a set of MCP (Model Context Protocol) servers that let AI agents query Check Point products and, for some products, change their settings. MCP is an open standard that defines how AI agents discover and invoke tools exposed by external systems. By publishing MCP servers, Check Point allows autonomous agents and LLM-powered copilots to interact with firewalls, threat intelligence, SASE infrastructure, and management APIs through a standardised protocol.

## What Is MCP

The Model Context Protocol is an open standard for AI agent tool access. It defines a structured interface through which an AI agent can:

1. **Discover** available tools and their parameters
2. **Authenticate** to a remote server with an OAuth access token (optional in the specification; a local server takes its credentials from the environment)
3. **Invoke** tools by passing structured input and receiving structured output
4. **Chain** multiple tool calls to accomplish multi-step workflows (the agent plans this, not the protocol)

MCP replaces ad hoc API integrations with a consistent protocol for capability discovery and structured tool input. Input validation and access control remain the job of each server — critical requirements when autonomous agents are executing security-sensitive operations.

## Check Point MCP Servers

Check Point's repository lists 21 MCP servers covering the major product areas:

| Server Category | Coverage |
|----------------|----------|
| Management | Queries on policies, rules, objects, topology, HTTPS Inspection, and logs; policy insights |
| Threat Prevention | Threat Prevention policies, indicators, IOC feeds, URL, IP and file reputation, file analysis with Threat Emulation |
| Gateways | Gaia interfaces and routing, cluster state, performance, connection debugging, Spark Firewall appliances |
| SASE | Regions, networks, gateways, and applications |
| Diagnostics | CPInfo files, CPView history |
| Other products | Cloud Firewall, WAF, Email Security, Mobile Security, Workforce AI, Exposure Management, documentation |

## Available Tools (Examples)

Representative tools exposed via MCP include: `show_simple_gateways`, `show_access_rulebase`, `find_zero_hits_rules`, `reputation_url`, `run_logs_query`, `scan_file`, `show_threat_indicators`, `list_networks`, `cphaprob_stat`, and `start_connection_analysis`.

## Security Considerations

Granting an AI agent access to security infrastructure demands rigorous controls:

- **Least-privilege tool access:** Give each agent only the MCP tools required for its specific task — a reporting agent should not have `publish_and_enforce` access (WAF server, where write tools are off by default)
- **Invocation monitoring:** Log every MCP call with full context — agent identity, tool name, parameters, timestamp, and response summary
- **Data flow controls:** Data returned by tools (internal IPs, policy details, logs) is exposed to the model, so choose the model provider with care and control the agent's output channel. Credentials stay with the MCP server and are not shared with the model
- **Scoped authentication:** Use separate credentials per agent and per server, with read-only permissions where possible, and rotate and revoke them

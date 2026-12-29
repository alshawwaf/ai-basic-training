# Check Point ThreatCloud AI

## Overview

ThreatCloud AI is the AI-powered threat intelligence engine behind Check Point security products. It aggregates and analyses telemetry and millions of indicators of compromise (IOCs) every day, using more than 50 engines. Check Point enforcement points, from Quantum gateways to endpoint agents, receive updates from ThreatCloud AI and can query it for verdicts, creating a collective defence model where a threat identified at one customer can be blocked at others.

## Data Sources

| Source | Telemetry |
|--------|-----------|
| Network sensors | Telemetry from 150,000 connected networks (Check Point's figure), for example DNS traffic; Quantum gateways send it URLs and file classifications to check |
| Endpoint agents | Telemetry from millions of endpoint devices, which also query it for unidentified IP, URL, and DNS addresses |
| Cloud networks | Data for the cloud network anomaly detection engine |
| Mobile devices | Data for the mobile phishing engine and the classifier of mobile remote access trojans (MRAT) |
| Email | Emails, for the static analysis engine and the language analysis (NLP) of HTML bodies |
| External feeds | Dozens of external feeds, plus the findings of Check Point Research |

## Machine Learning Models

ThreatCloud AI combines AI-based and traditional engines, each built for a specific threat detection task. Check Point [lists some of them with their technology (checkpoint.com)](https://www.checkpoint.com/ai/threatcloud/engines/):

- **Deep learning** for DNS tunnelling (the DeepTunnel engine): Check Point Research describes its DeepDNS model as a [gated recurrent unit autoencoder (research.checkpoint.com)](https://research.checkpoint.com/2023/tunnel-warfare-exposing-dns-tunneling-campaigns-using-generative-models-coinloader-case-study/) trained on DNS traffic, which gives a malicious verdict when it cannot reconstruct a set of queries well
- **Machine learning** for phishing and malicious documents: engines that judge the content of a web page (Zero-Phishing), the image similarity to a known brand (brand spoofing), and the layout of a PDF (DeepPDF)
- **NLP** for phishing emails: natural language processing of the HTML body, next to static analysis of the email

## Key Outputs

| Output | Description |
|--------|-------------|
| Threat verdicts | Classification with severity, confidence, and a risk score from 0 to 100 for files, URLs, domains, and IP addresses (Reputation Service API) |
| Malware signatures | Created for new malware that the sandbox (Threat Emulation) finds, then used by the other protections |
| Campaign hunting | A search from known IOCs for similar ones, for example domains registered in the same pattern |

## Real-Time Global Updates

When ThreatCloud AI identifies a new threat — whether through ML model detection, sandbox analysis, or external intelligence — it shares the new threat information with the other protections and customers. Check Point states that new threat signals are [shared globally in less than 2 seconds (checkpoint.com)](https://www.checkpoint.com/infinity/). Gateways receive signature updates and can also query ThreatCloud for the reputation of a URL, so a zero-day detected in one customer's environment can then be blocked at others.

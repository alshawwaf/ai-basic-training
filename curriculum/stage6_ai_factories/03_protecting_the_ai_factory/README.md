# Protecting the AI Factory

A firewall at the edge of the network does not see what one server sends to another. An agent on the server uses the machine that the customer sells. This session shows the third place, the network card, and the Check Point firewall that runs there.

> **Stage:** 6  |  **Time:** 60 min  |  **Format:** Interactive lesson, no lab needed

---

## Overview

You know Check Point firewalls: policy, SmartConsole, SIC, Software Blades. You finished lessons 6.1 and 6.2, so you know what prefill, decode and the KV cache are. After this lesson you can:

- say where a firewall can stand in an AI factory, and why it moved onto the network card
- say what is inspected and what is not
- describe how the Check Point AI Factory Firewall is built, managed and enrolled
- write one rule idea for each threat
- answer the questions a customer asks first

The facts about the product come from two Check Point documents: the *AI Factory Firewall Getting Started Guide* v1.92 of 1 December 2026, and support article **sk184795**. Both, and the packages, are on Check Point's support site and change often. **Check sk184795 before every deployment.**

---

## 1. Three kinds of traffic

One inference service makes three kinds of traffic. Each has its own threat. The fourth threat is about direction: data that leaves.

| Path | What travels on it | Threat |
|:-----|:-------------------|:-------|
| **North-south** | Clients call an OpenAI-compatible API over HTTPS, through a gateway. The answer streams back | **Front-door abuse:** stolen API keys, floods that burn capacity, abusive prompts |
| **East-west** | Servers talk to each other over the data center network. The KV cache goes from the prefill server to the decode server, and out to storage | **Lateral movement:** one server taken over, then the next |
| **Model supply chain** | Model weights go from a registry to the servers | **A poisoned or stolen model:** changed weights in, or the weights out |
| **Data leaving** | A connection from inside to somewhere outside | **Theft:** prompts, answers and weights carried out |

Two numbers help in a conversation:

- GitGuardian counted over 1.2 million leaked AI-service secrets on public GitHub in 2025. Stolen keys are normal, not rare.
- Llama 3.1 405B is about 812 GB. At 100 gigabits per second: 812 × 8 = 6,496 gigabits, divided by 100 = about 65 seconds. Every new replica pulls it again. Mistral Large is about 245 GB and Kimi K2 about 1.03 TB.

### Where can the firewall stand?

| Place | What it sees | Why it is not enough, or why it works |
|:------|:-------------|:--------------------------------------|
| **At the perimeter only** | The front door | It never sees server-to-server traffic. Lateral movement and the KV cache travel there |
| **An agent on the GPU server** | The machine it runs on | It uses CPU, memory and PCIe bandwidth, which is what the customer sells. It needs a footprint in every tenant workload, and it dies with the host |
| **On the network card** | What enters and leaves the server through the card, also traffic to another server | It runs beside the workload, not inside it. Every server already has a network card |

Two other ideas come up. An access list on a switch is not stateful inspection and knows no identity. A mirror port can watch but cannot enforce. Neither follows a workload that moves.

---

## 2. A computer on a card

A **DPU** (Data Processing Unit) is a network card with a general-purpose processor on it. NVIDIA's **BlueField-3** is the one in this lesson. Four things belong to the card itself: a **processor**, **memory**, an **operating system** with its own login, and the **network ports**.

| BlueField-3 DPU | NVIDIA's published specification |
|:----------------|:---------------------------------|
| Processor | 16 Arm A78 cores |
| Memory | 32 GB DDR5 |
| Storage | 40 GB eMMC and a 128 GB SSD |
| Network | Two QSFP112 ports. The B3240 reaches 400 Gb/s, the B3220 runs at 200 Gb/s |
| Management | A 1 GbE port and the card's own baseboard management controller |
| Host connection | PCIe Gen 5 x16 |
| Power | A B3220 also needs an 8-pin ATX power cable, which is not in the box |

These are the figures of the card. The optical modules, the switch ports and the server's PCIe slot can set a lower limit. Ask about them before you talk about speed.

### The three modes

| Mode | Arm cores | What it means for a firewall |
|:-----|:----------|:-----------------------------|
| **DPU mode** | On. The host's traffic runs through a virtual switch on them | A firewall can run in the path of the traffic. DPU cards ship like this |
| **NIC mode** | Off. The card is a plain network adapter | Nothing can run on the card. SuperNIC cards ship like this |
| **Zero Trust mode** | The host cannot reach them | The host administrator cannot reach the card at all. Check sk184795 before you plan the firewall in this mode |

So "we have BlueField-3" is not yet an answer. Ask: **in which mode?**

### The names you will meet

| Name | Where it sits | What it carries |
|:-----|:--------------|:----------------|
| `p0`, `p1` | The two network ports, facing the data center network | Channel 0 and channel 1 |
| `pf0hpf`, `pf1hpf` | The host's side of each channel, as the card sees it | The same two channels, on the way to the host |
| `oob_net0` | The card's own 1 GbE port | Management of the card |
| `tmfifo_net0` | A point-to-point link over PCIe, one end on the host and one on the card | The administrator's login from the host to the card |

Three software words: the **BFB** is the software bundle written onto the card. **DOCA** is NVIDIA's software framework for it. **DOCA-Host** is the driver package on the host server.

**How separate is the card?** In DPU mode the Arm side manages the traffic path. Root on the host is outside that path, and the firewall does not die with the host. But root on the host still holds a management channel to the card. Say both.

**BlueField-4** was announced by NVIDIA in October 2025, with 64 Arm cores and 800 Gb/s (NVIDIA's figures). sk184795 lists it. In December 2026 every documented procedure is written for BlueField-3.

---

## 3. What is inspected

The firewall is a **bump in the wire**. It works in Bridge Mode, so it is not a routed hop. The workload keeps its addresses and its default gateway. In each of the two channels the firewall stands between the network side and the host side. The product needs five Scalable Functions, which are virtual interfaces inside the DPU: two per channel and one for management.

At install time you answer one question per channel:

- **Entire workload:** you name the host's interface, for example `pf0hpf`. The whole channel goes through the firewall.
- **Specific workload:** you name a Virtual Function, for example `pf0vf0`, and the destination address of one worker. Only that traffic is inspected. The Virtual Function must exist on the host first.

### Three checks

A flow is enforced only if all three are true:

1. **Through the DPU.** It enters or leaves the server through this card.
2. **On a protected channel.** The card leads this channel, or this Virtual Function, through the firewall.
3. **Selected for inspection.** With hardware acceleration on, the Traffic Selection mode and rules send it to the firewall and not past it.

GPU-to-GPU traffic on the GPU fabric fails the first check. It never reaches the card.

### Three ways through the card

| Way | When | Inspection and log |
|:----|:-----|:-------------------|
| **In software** | Hardware acceleration is off, or the connection does not qualify for it. Every packet goes through the firewall | Yes |
| **Accepted, then in hardware** | Hardware acceleration is on, the Firewall is the only blade, the connection is TCP or UDP over IPv4, and the policy accepted it | The first packets are inspected, the policy decides, then the card forwards the rest |
| **Bypassed** | A Traffic Selection mode or rule sends it past the firewall | No inspection, no log, no enforcement |

By default the card takes over a connection after 10 MB and about 7,000 packets. A low-latency mode does it as soon as the connection is accepted. The number of offloaded connections per interface is limited. Near the limit, new connections stay in software.

### Traffic Selection

Traffic Selection needs hardware acceleration. It has a mode, and rules with the action `aiff` (send to the firewall) or `skip` (send past it).

| Mode | What goes to the firewall |
|:-----|:--------------------------|
| `default` | Everything, except traffic that a `skip` rule names, and except RoCEv2 |
| `skip` | Only traffic that an `aiff` rule names |
| `bypass` | Nothing. For an upgrade or planned maintenance |

**RoCEv2** is remote memory access over the network, on UDP port 4791. With hardware acceleration on, it is skipped by default. To inspect it, add a rule for UDP 4791 with the action `aiff`.

The mode and the rules are read when the gateway is deployed. To change them, you deploy again. So when somebody asks "what is inspected?", ask two things back: is hardware acceleration on, and with which mode and rules was the gateway deployed? The log cannot tell you, because bypassed traffic is not logged.

---

## 4. The firewall on the card

The **AI Factory Firewall** (AIFF) is a Check Point Security Gateway in a container. It runs on the DPU's Arm cores, in the path of the traffic, below the tenant's operating system. Policy, logs and SmartConsole are the ones you know.

| Name | Meaning | Where it appears |
|:-----|:--------|:-----------------|
| **AIFF** | AI Factory Firewall, the product | Catalog, Guide, the installer `AIFFctl` |
| **GWAC** | Gateway as Container, the internal name | Container name, image tag, `GWAC_` variables |
| **AI Cloud Protect** | The former name | Fields such as `aicp_policy_name`, NVIDIA's NGC catalog |

| Date | Step |
|:-----|:-----|
| 19 March 2024 | Announced with NVIDIA as AI Cloud Protect |
| 28 October 2025 | Available for on-premises enterprise deployments |
| 23 March 2026 | Orderable as AI Factory Firewall. Guide v1.85 |
| October 2026 | Guide v1.91, image based on R82.10 |
| 1 December 2026 | Guide v1.92, image based on R82.20, Traffic Selection Rules added |

### What it can do and what it cannot

| Supported (11 blades) | Not supported (5 features) |
|:----------------------|:---------------------------|
| Firewall, IPS, Monitoring, HTTPS Inspection, Identity Awareness, Anti-Bot & Advanced DNS, Anti-Virus, Application Control, URL Filtering, Anti-Spam & Email Security, Content Awareness | ClusterXL, Scalable Platform, VSNext, traditional VSX, SD-WAN |

**Deep inspection is software** on the card's Arm cores. There is no hardware engine that does IPS or Anti-Virus for the firewall. Hardware acceleration only forwards connections that are already accepted, and only when the Firewall is the only blade.

### Published figures

| Figure (per Check Point's page, November 2026) | Value |
|:-----------------------------------------------|:------|
| Firewall throughput per DPU | 40 Gbps |
| Threat prevention | 3.3 Gbps |
| Concurrent connections | 3.2 million |
| New connections per second | 61,000 |

The page states no test conditions, no traffic mix and no BlueField model. For the customer's own traffic, the answer is a test on their hardware. Do not mix these figures with those of the Quantum Force appliances.

### Shipping and upgrades

- **Three packages:** one for the Management Server, two for the DPU (the installer, and the container images).
- **One DPU:** run `./AIFFctl install` on the card.
- **Many DPUs:** NVIDIA's DOCA Platform Framework (DPF) with a Helm chart from the customer's private registry. This changes the delivery, not the firewall.
- **Upgrade:** a new container image through the same installer. Plan a maintenance window: traffic stops until the new container runs, and the Guide gives no duration.
- **Remove:** `sudo ./AIFFctl uninstall` on the card.

---

## 5. Managing many tenants

There are two roles. The **Data Center Provider** owns the Management Server. The **End-Customer**, or tenant, owns the workloads and installs the firewall on the cards. Each tenant gets its own Domain, and Domain B never sees Domain A.

| Piece | What it is |
|:------|:-----------|
| **MDSMS** | Multi-Domain Security Management Server: one server with isolated Domains |
| **Domain** | One per tenant, with its own Domain Management Server |
| **GPC** | Group Policy Controller: a Security Gateway with the Firewall and Identity Awareness blades. The identity hub of one Domain |
| **CloudGuard Controller** | The part of management that reads the tenant's Kubernetes objects |
| **SIC** | The encrypted channel between management and what it manages |
| **The gateway** | The firewall container on each DPU |

Three flows, three paths:

| Flow | Path |
|:-----|:-----|
| **Policy** | Domain → each gateway, directly. The GPC gets an install of its own |
| **Identities** | Kubernetes cluster → CloudGuard Controller → GPC (Identity Web API) → gateways (Identity Sharing) |
| **Logs** | Each gateway → Domain |

**The GPC does not distribute or cache policy.** When you install, select the Group-Policy-Controller object and each gateway.

Because identities have their own path, a rule can name a label such as `app=inference`. When a new pod with that label starts, the contents of the object are updated. The rule does not change, so there is nothing to publish and nothing to install. Only the first import of such an object needs one policy install.

A single Security Management Server and Smart-1 Cloud are supported alternatives.

---

## 6. Zero Touch

Two script runs and one file:

1. The provider runs `config_MDS.py` **once per management server**: address pool for Domains, Global Policy assignment, Kubernetes service group.
2. The provider runs `createDomain.py` **once per tenant**: Domain, administrator, GPC object, policy package `AIFF_Default_Policy`. It writes `zero_touch_parameters.json`.
3. The file goes to the tenant.
4. The tenant runs `./AIFFctl install` and answers `y` to Zero Touch. With `n`, the classic manual way in SmartConsole follows.
5. The gateway enrolls itself in four stops: **object, blades, SIC, policy**.

```json
{
  "MGMT_SERVER_IP": "192.0.2.10",
  "MGMT_SERVER_FINGERPRINT": "<SERVER_FINGERPRINT>",
  "MGMT_API_KEY": "<API_KEY>",
  "DOMAIN_NAME": "Tenant-A",
  "POLICY_NAME": "AIFF_Default_Policy"
}
```

| Field | What it holds |
|:------|:--------------|
| `MGMT_SERVER_IP` | The Domain Management Server, never the multi-domain server |
| `MGMT_SERVER_FINGERPRINT` | The fingerprint of the server's certificate: the trust anchor |
| `MGMT_API_KEY` | **The credential** |
| `DOMAIN_NAME` | The Domain to join |
| `POLICY_NAME` | The policy that the gateway installs on itself |
| `MAAS_TUNNEL_TOKEN` | Only for Smart-1 Cloud |

**Trust in two directions.** The fingerprint lets the gateway check the server before it sends anything. The API key then proves the gateway to the server. With a wrong fingerprint, the key never leaves the card.

**The order tells you where it stopped.** An object with blades but without trust stopped at SIC. A trusted gateway without the intended policy stopped at the policy. This follows from the order of the steps; real error messages are in the vendor's documentation.

**Treat the whole file as a credential.** One per tenant, sent by a separate and safe way, never in a repository, key replaced when the tenant leaves.

---

## 7. Rules, limits and the customer's questions

### One rule idea per threat

The rule names and port numbers below are an example. They are not product defaults.

| Rule | Source | Destination | Service | Action | Threat it answers |
|:-----|:-------|:------------|:--------|:-------|:------------------|
| `Allow-Inference` | Clients | Inference servers | 8000 (REST), 8001 (gRPC), 8002 (metrics), HTTPS | Accept, Log | Front-door abuse |
| `Drop-Client-SSH` | Clients | Inference servers | SSH | Drop, Log | Front-door abuse |
| `Log-Server-To-Server` | GPU nodes | GPU nodes | Any | Accept, Log | Lateral movement |
| `Allow-Model-Pull` | GPU nodes | Model repository | HTTPS | Accept, Log | Model supply chain |
| `Drop-Repository-Calls` | Model repository | Any | Any | Drop, Log, Alert | Model supply chain |
| `Drop-Other-Destinations` | Inference servers, GPU nodes | **Not** the named networks | Any | Drop, Log | Data leaving |
| `Cleanup` | Any | Any | Any | Drop, Log | Everything else |

- The SSH rule exists for its log line. A drop on a named rule is evidence.
- The east-west rule accepts first, because on day one nobody knows what is normal. Harden it from the log.
- The repository rule does not break the pulls. The firewall is stateful, so replies pass. Only a new connection from the repository is dropped.
- Name labels instead of addresses where pods come and go. A rule with an old address stops matching after a restart. Labels can have a price: the identities reach the gateways by Identity Sharing, a part of Identity Awareness, and with any second blade on, hardware acceleration no longer applies. We conclude this from the two rules together, so check the vendor's documentation.
- Set the action of the last rule yourself and check it.

### What it does not do

- GPU-to-GPU traffic never reaches the card.
- Bypassed traffic is not inspected and not logged.
- The meaning of a prompt is another layer. See lesson 5.3, AI Guardrails.

### Check Point's five layers

| Layer | What stands there |
|:------|:------------------|
| 1. AI-native application security | The AI applications and their models |
| 2. Perimeter and network | Maestro Hyperscale |
| 3. **Host level, on the DPU** | **AI Factory Firewall** |
| 4. AI threat detection | NVIDIA DOCA Argus with ThreatCloud AI |
| 5. Workloads and Kubernetes containers | Illumio and Akamai Guardicore |

### Short answers

| The customer says | You say |
|:------------------|:--------|
| "It will cost me GPU cycles." | It runs on the card's Arm cores. Nothing is installed in the workload |
| "My perimeter firewall covers this." | It never sees server-to-server traffic inside the factory |
| "Our pods change address with every deploy." | Rules name labels. The controller keeps the addresses current |
| "Does it secure my GPU interconnect?" | No. That traffic never crosses the card |
| "How is a tenant kept apart?" | Its own Domain, with its own Domain Management Server, administrator and policy |
| "Zero Touch sounds like a security hole." | The gateway checks the server first and sends the key only after that |
| "Is my RDMA traffic inspected?" | The fabric: never. RoCEv2 across the card: skipped by default with acceleration on, and a rule can bring it in |
| "What does IPS cost me?" | Hardware acceleration. The gateway then inspects in software |
| "How do I know nothing slips past?" | Read the mode and rules of the deployment. The log cannot show bypassed traffic |
| "Can I upgrade without an outage?" | Plan a window. The Guide gives no duration |

---

## Sources

| Source | Publisher and date | Used for |
|:-------|:-------------------|:---------|
| AI Factory Firewall Getting Started Guide v1.92 (support site) | Check Point, 1 December 2026 | Modes of protection, hardware acceleration, Traffic Selection, Zero Touch, DPF, upgrade |
| AI Factory Firewall Getting Started Guide v1.91 (support site) | Check Point, October 2026 | Definition of the DPU and of the product, `MAAS_TUNNEL_TOKEN`, Zero Touch prompt |
| sk184795, AI Factory Firewall (support site) | Check Point, December 2026 | Threats, blades, limitations, Bridge Mode, packages, BlueField-4 |
| [AI Data Center & AI Factory](https://www.checkpoint.com/solutions/ai-factory-ai-datacenter-security/) | Check Point, accessed 29 November 2026 | Performance figures, five layers, GPU-to-GPU limit |
| [Check Point and Nvidia AI Security Partnership](https://www.checkpoint.com/ai/factory-firewall/) | Check Point, accessed 29 November 2026 | Performance figures |
| [Check Point to Set New Standard for Securing AI Cloud Infrastructure at Scale with NVIDIA](https://www.checkpoint.com/press-releases/check-point-to-set-new-standard-for-securing-ai-cloud-infrastructure-at-scale-with-nvidia/) | Check Point, 19 March 2024 | History |
| [Check Point Redefines AI Security for Enterprises with AI Cloud Protect Powered by NVIDIA BlueField](https://www.checkpoint.com/press-releases/check-point-redefines-ai-security-for-enterprises-with-ai-cloud-protect-powered-by-nvidia-bluefield/) | Check Point, 28 October 2025 | History, BlueField-4 plan |
| [Check Point Releases AI Factory Security Blueprint](https://www.checkpoint.com/press-releases/check-point-releases-the-ai-factory-security-blueprint-a-definitive-architecture-to-protect-the-ai-factory-from-gpu-to-governance/) | Check Point, 23 March 2026 | History, blueprint |
| [AI Factory Firewall in the NGC Catalog](https://catalog.ngc.nvidia.com/orgs/nvidia/doca-checkpoint/containers/aicp/-) | NVIDIA, accessed 29 November 2026 | The former name |
| BlueField-3 Networking Platform User Guide: [Specifications](https://networking-docs.nvidia.com/bf3dpu/specifications) and [Introduction](https://networking-docs.nvidia.com/bf3dpu/introduction) | NVIDIA, updated 17 and 10 November 2026 | The card |
| [Modes of Operation](https://networking-docs.nvidia.com/bsp/4131/modes-of-operation), BlueField BSP v4.13.1 | NVIDIA, accessed 29 November 2026 | The three modes |
| [Kernel Representors Model](https://networking-docs.nvidia.com/bsp/480/kernel-representors-model), BlueField BSP v4.8.0 | NVIDIA, accessed 29 November 2026 | Interface names |
| [SoC Management Interface (RShim)](https://networking-docs.nvidia.com/bsp/4120/soc-management-interface-rshim), BlueField BSP v4.12.0 | NVIDIA, accessed 29 November 2026 | The management channel from the host |
| [DOCA Release Notes](https://networking-docs.nvidia.com/doca/archive/3-6-0/doca-release-notes) v3.6.0 | NVIDIA, accessed 29 November 2026 | DOCA and DOCA-Host |
| [NVIDIA Extends Data Center Infrastructure Processing Roadmap with BlueField-3](https://nvidianews.nvidia.com/news/nvidia-extends-data-center-infrastructure-processing-roadmap-with-bluefield-3) | NVIDIA, 12 April 2021 | Date of the card |
| [Inside the NVIDIA Rubin Platform: Six New Chips, One AI Supercomputer](https://developer.nvidia.com/blog/inside-the-nvidia-rubin-platform-six-new-chips-one-ai-supercomputer/) | NVIDIA, 5 January 2026 | BlueField-4 |
| [NVIDIA NIM for LLMs](https://docs.nvidia.com/nim/large-language-models/latest/introduction.html) and [NVIDIA Dynamo](https://developer.nvidia.com/dynamo) | NVIDIA, accessed 29 November 2026 | The API, moving the KV cache |
| [DistServe: Disaggregating Prefill and Decoding for Goodput-optimized LLM Serving, arXiv 2401.09670](https://arxiv.org/abs/2401.09670) | Zhong et al., 6 June 2024 | Prefill and decode on different GPUs |
| Hugging Face model API: [meta-llama/Llama-3.1-405B-Instruct](https://huggingface.co/api/models/meta-llama/Llama-3.1-405B-Instruct?expand%5B%5D=usedStorage&expand%5B%5D=safetensors), mistralai/Mistral-Large-Instruct-2411, moonshotai/Kimi-K2-Instruct | Hugging Face, accessed 29 November 2026 | Model sizes |
| [The State of Secrets Sprawl 2026](https://blog.gitguardian.com/the-state-of-secrets-sprawl-2026/) | GitGuardian, accessed 25 November 2026 | Leaked AI-service secrets |

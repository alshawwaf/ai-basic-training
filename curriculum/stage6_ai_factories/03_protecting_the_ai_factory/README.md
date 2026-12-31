# Protecting the AI Factory

A firewall at the edge of the network does not see what one server sends to another. An agent on the server uses the machine that the customer sells. This lesson shows the third place, the network card, and the Check Point firewall that runs there.

> **Stage:** 5, AI Factories  |  **Time:** 60 min  |  **Format:** interactive lesson, no lab

You need the two lessons before it, The Token Machine and Inside the AI Factory. You also need to know Check Point basics: policy, SmartConsole, SIC and Software Blades.

## The seven steps

| Step | The question it answers |
|:-----|:------------------------|
| [Three Kinds of Traffic](1_three_kinds_of_traffic/lecture.md) | What moves through one service, who attacks it, and where can a firewall stand? |
| [A Computer on a Card](2_a_computer_on_a_card/lecture.md) | What is a DPU, and why does its mode matter? |
| [What Is Inspected](3_what_is_inspected/lecture.md) | Which flows reach the firewall, and which leave no log? |
| [The Firewall on the Card](4_the_firewall_on_the_card/lecture.md) | What can it do, and what does IPS cost? |
| [Managing Many Tenants](5_managing_many_tenants/lecture.md) | How do policy, identities and logs travel? |
| [Zero Touch](6_zero_touch/lecture.md) | How does a gateway enroll itself safely? |
| [Rules, Limits and Questions](7_rules_limits_and_questions/lecture.md) | What does the policy look like, and what do customers ask? |

## Check before you promise

The product facts come from two Check Point documents, the *AI Factory Firewall Getting Started Guide* v1.92 of 1 December 2026 and the support article **sk184795**. Both change often. Read sk184795 again before every deployment.

## Sources

| Source | Publisher and date | Used for |
|:-------|:-------------------|:---------|
| AI Factory Firewall Getting Started Guide v1.92 (support site) | Check Point, 1 December 2026 | Modes of protection, hardware acceleration, Traffic Selection, Zero Touch, DPF, upgrade |
| AI Factory Firewall Getting Started Guide v1.91 (support site) | Check Point, October 2026 | Definition of the DPU and of the product, `MAAS_TUNNEL_TOKEN`, Zero Touch prompt |
| sk184795, AI Factory Firewall (support site) | Check Point, December 2026 | Threats, blades, limitations, Bridge Mode, packages, BlueField-4 |
| [AI Data Center & AI Factory](https://www.checkpoint.com/solutions/ai-factory-ai-datacenter-security/) | Check Point, read in December 2026 | Performance figures, five layers, GPU-to-GPU limit |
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
| [The State of Secrets Sprawl 2026](https://blog.gitguardian.com/the-state-of-secrets-sprawl-2026/) | GitGuardian, read in December 2026 | Leaked AI-service secrets |

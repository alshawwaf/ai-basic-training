# The Firewall on the Card

A customer asks for 40 gigabits per second and for IPS on every server. Both stand on the product page, but not in the same figure. To answer well you need to know what runs on the card, and which work it does in software.

## The gateway you know, in a container

The **AI Factory Firewall** (AIFF) is a Check Point Security Gateway in a container. It runs on the Arm cores of the DPU, in the path of the traffic and below the tenant's operating system. The rules, the logs and SmartConsole are the ones you use today.

Older material uses other names. **AI Cloud Protect** was the name at the announcement in March 2024 and at the release for on-premises data centers in October 2025. Since March 2026 the product can be ordered as AI Factory Firewall. In container names and variables you will meet **GWAC**, for Gateway as Container.

## What it does, and what it leaves out

The support article sk184795 lists eleven supported blades. Next to the Firewall they include IPS, Anti-Bot, Anti-Virus, Application Control, URL Filtering, HTTPS Inspection and Identity Awareness.

Five features are not supported: ClusterXL, Scalable Platform, VSNext, traditional VSX and SD-WAN. ClusterXL matters most in a design talk. There is no failover pair on the card, so high availability must come from the service itself. If a server or its card fails, other servers have to take over the requests.

## Why IPS is twelve times slower

Check Point publishes these figures for one DPU:

| Figure | Value |
|:-------|:------|
| Firewall throughput | 40 Gbps |
| Threat prevention throughput | 3.3 Gbps |
| Concurrent connections | 3.2 million |
| New connections per second | 61,000 |

Source: Check Point, "AI Data Center & AI Factory", read in December 2026. The page names no test conditions and no card model.

Why is the second figure twelve times smaller? Threat prevention looks inside the traffic, and that is software on the Arm cores. The card has no engine that runs IPS for the firewall. Acceleration only forwards connections that are already accepted, and only while the Firewall is the single active blade. Switch on IPS and every packet goes back to the cores.

A model pull makes the difference visible. This is our arithmetic, for one server that has the full published rate for itself:

- Llama 3.1 405B is about 812 GB, or 6,496 gigabits.
- At 40 Gbps the pull takes about 2.7 minutes.
- At 3.3 Gbps it takes about 33 minutes.

Half an hour can be acceptable for a weekly rollout. It is not acceptable when ten new copies must start because the load jumps. So do not ask "do you want IPS?". Ask which servers need it, and what they pull. Then test with the customer's own traffic on their own hardware.

## How it arrives and how it is replaced

There are three packages: one for the management server, and two for the card (the installer and the container images). On one server you run the installer, `./AIFFctl install`. For hundreds of servers, NVIDIA's DOCA Platform Framework rolls the same container out from the customer's private registry. Only the delivery changes, not the firewall.

An upgrade is a new container image, not a new operating system on the card. It still needs a maintenance window: traffic stops from the moment the old container ends until the new one runs. The Getting Started Guide gives no duration, so do not promise one.

The product moves fast. The Guide went from version 1.85 in March 2026 to 1.92 in December, and the image changed its base from R82.10 to R82.20. Read sk184795 before every deployment.

> **Security angle:** Name the missing ClusterXL in the first meeting. A customer who finds it in the design review will doubt your other answers. Then turn it into the right question: what happens to the service today when one GPU server fails? Inference services usually run several copies, and that is the plan for the card too.

<!-- next callout -->

> **Takeaway:** It is the same Check Point policy in a new place. First ask which blades must run, because IPS on the card costs the hardware acceleration.

# What Is Inspected

The log is empty. Is the network quiet, or does the traffic pass the firewall by? On a network card both are possible, and the log cannot tell you which. You need three questions, and the configuration with which the gateway was deployed.

## A bump in the wire

The firewall works in **Bridge Mode**. It is not a routed hop, so the servers keep their addresses and their default gateway. Packets go in at the network side of a channel and come out at the server side.

The installer asks for each channel what to protect. **Entire workload** means the whole channel: you name the server's interface, for example `pf0hpf`. **Specific workload** means one worker: you name its Virtual Function, for example `pf0vf0`, and its address. A Virtual Function is a virtual network interface that the card gives to one workload, and it must exist before the install.

The second choice is precise, and easy to misread. With three workers on the server and one of them named, the other two run without inspection.

## Three questions for every flow

A flow is enforced only if all three answers are yes:

1. **Does it cross this card?** GPU-to-GPU traffic on the GPU fabric does not.
2. **Is it on a protected channel?** The answer was given at install time.
3. **Is it sent to the firewall?** With hardware acceleration on, a setting named Traffic Selection decides this.

Take a storage server that talks to a GPU node over RoCEv2, a protocol for direct memory access over the network that uses UDP port 4791. It crosses the card: yes. The channel is protected: yes. Hardware acceleration is on, and by default RoCEv2 is then skipped: no. The flow is real, it is fast, and it is not inspected.

To bring it in, you add a Traffic Selection rule for UDP 4791 with the action `aiff`, which means "send it to the firewall". The opposite action, `skip`, sends a flow past it.

## What acceleration takes over

Without hardware acceleration every packet goes through the firewall software on the Arm cores. With it, the firewall checks the start of a connection and the policy decides. Then the card forwards the rest by itself. Four conditions must be true: the Firewall is the only blade, the protocol is TCP or UDP, the connection uses IPv4, and the policy has accepted it.

By default the card takes over after 10 MB and about 7,000 packets; a low-latency mode does it as soon as the policy has accepted the connection. Look at two connections from the same service:

- A chat answer is a few kilobytes of text. It ends long before 10 MB, so all of it stays in software.
- A pull of Llama 3.1 405B is about 812 GB. The first 10 MB are about 0.001% of it. The card forwards nearly everything else.

So acceleration helps with the large, dull transfers, and that is where the load is. The number of connections the card can take over is limited; beyond it, new ones stay in software. Both connections were still decided by the policy. That is the difference from a **bypass**, where the firewall never sees the first packet.

<div class="lecture-visual"><img src="/static/lecture_assets/af_acceleration.png" alt="Three connections. The policy decides on a chat answer, which stays in the firewall software to its end, and on a model pull of 812 gigabytes, where the software handles the first 10 megabytes and the card hardware forwards the rest. A bypassed flow has no decision, no inspection and no line in the log."><div class="vis-caption">The first two connections pass the policy, the third does not. The model pull is drawn with the default limit of 10 MB, for a gateway with the Firewall as its only blade.</div></div>

## Why the log cannot answer

Traffic Selection has three modes. In `default`, everything goes to the firewall except RoCEv2 and what a `skip` rule names. In `skip`, nothing goes there except what an `aiff` rule names. In `bypass`, nothing goes there at all; it is meant for upgrades and maintenance.

The mode and the rules are read when the gateway is deployed. A change needs a new deployment, so the running configuration can be looked up. Bypassed traffic leaves no line in the log, not even one that says "bypassed".

> **Security angle:** After a maintenance window in `bypass` mode, the gateway knows nothing about connections that opened in that time. Write down when the window began and ended. If an investigation later touches those hours, the logs of the switches and servers are all you have.

<!-- next callout -->

> **Takeaway:** An empty log proves nothing on its own. Ask if acceleration is on, and with which mode and rules the gateway was deployed.

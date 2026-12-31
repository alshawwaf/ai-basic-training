# The AI Factory

A bank wants to run its own assistant for 20,000 employees. One model on one server will not serve them all. It needs many servers with copies of the model, and at that scale the room full of machines gets a name: an **AI factory**. Electricity and data go in, tokens come out. For you the question is where a firewall belongs in it.

## Many servers, many users, one pass

An AI factory is the last picture many times over. Some servers hold full copies of a model, others share one that is cut into blocks.

A server does not work on one user at a time. The settings are the same for everybody, so prompts from many users go through in the same pass, as passengers share a train. That is why a factory cares so much about full trains: a GPU that waits earns nothing and still has to be paid for. The next lesson, "Inside the AI Factory", follows the money.

## Two kinds of traffic

Everything on the wires belongs to one of two groups, and they use different network cards.

| | GPU-to-GPU traffic | Everything else |
|:--|:--|:--|
| What travels | The model's own numbers, during a pass | Prompts in, tokens out, model files and data from storage |
| Who talks | GPUs that hold parts of one model | Users, apps, storage, management |
| Network card | 8 SuperNICs, one for each GPU | 1 DPU |
| What matters most | The shortest delay | Control over who gets in and what gets out |

The counts are those of an NVIDIA [reference design](https://docs.nvidia.com/enterprise-reference-architectures/hgx-ai-factory-h100-h200-b200/latest/components.html) for servers with eight GPUs. In a room of 12 such servers, that is 96 GPUs with 96 SuperNICs, and only 12 DPUs. All that enters or leaves the servers for users and storage passes those 12 doors.

> **Note:** The film calls GPU-to-GPU traffic "east-west" and everything else "north-south". In the lesson "Protecting the AI Factory", east-west has its usual meaning for a security team: one server talking to another across the data centre network. That traffic does pass the DPU.

## A door with its own computer

A **DPU** (data processing unit) is a network card with a computer on it: its own processor, its own memory, its own operating system. It can look at traffic before the server sees it.

Check Point's [AI Factory Firewall](https://www.checkpoint.com/ai/factory-firewall/) runs there. It uses the processor of the card, so it takes no time from the GPUs that the customer has paid for. It also stands outside the server's own operating system. An attacker who takes over the server has not yet taken over the firewall.

It has a clear limit as well. The firewall sees what crosses its card. The numbers that GPUs exchange on the SuperNICs never come past it.

<div class="lecture-visual"><img src="/static/lecture_assets/af_card_beside_server.png" alt="One server with two ways out. Users, apps and storage reach the host only through the DPU, which runs the firewall on its own processor, memory and system. Eight GPUs each have a SuperNIC that leads to GPUs in other servers, not past the firewall."><div class="vis-caption">The firewall runs on a second computer between the outside and the host. The eight lines at the bottom leave the server by another way. A simplified drawing.</div></div>

> **Security angle:** Draw this for a customer: a server, eight cards for the GPUs, one card for the rest of the world. Then ask what is inspected at that one card today. You may hear "the perimeter firewall does that". That firewall sees who enters the building, but not what one server sends to the next.

<!-- keeps the two boxes apart -->

> **Takeaway:** In an AI factory the GPUs make the product, and one card per server is the door to the outside. A firewall on that card protects the door without taking GPU time.

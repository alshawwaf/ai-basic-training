# Three Kinds of Traffic

An attacker who holds one GPU server wants the next one, and then the model. Which firewall sees that? Usually none, because the traffic never comes near the edge of the network. This lesson looks at the place that does see it: the network card of the server.

## What the firewall engineer sees

Two words come back from the lesson Inside the AI Factory. Prefill reads the whole prompt; decode writes the answer, one token at a time. Large services often run the two on different servers, so the working memory of the request, the **KV cache**, must travel from one to the other.

For a firewall, such a service is three kinds of traffic:

- **North-south** is the front door. Clients call an API over HTTPS, through a gateway, and the answer streams back.
- **East-west** is server to server on the data center network. The KV cache can travel here, and it can also move out to storage.
- **The model supply chain** runs from a registry to the servers. Every new copy of the service pulls the model weights.

> **Note:** Some documents, and Check Point's own product page, use "east-west" for GPU-to-GPU traffic. In this lesson the word always means server to server on the data center network. Ask which one the customer means.

## Each path has its own attacker

The front door attracts stolen API keys, floods that burn paid capacity, and abusive prompts. Stolen keys are common: GitGuardian counted 1,275,105 leaked secrets of AI services on public GitHub in 2025, 81% more than a year earlier.

East-west traffic is where **lateral movement** happens. One container is taken over, and from there the attacker tries SSH, storage and management ports on the neighbours. You know the pattern from every flat server network. The servers are only more expensive.

The supply chain carries one asset in two directions. Changed weights can come in, and the real weights can go out. That second direction leads to a fourth threat, which can use any path: **data leaving**. Prompts, answers and weights travel out on a connection that a server inside has opened.

The size of the weights helps you here. Llama 3.1 405B is about 812 GB. At 100 gigabits per second that is 6,496 gigabits divided by 100, or about 65 seconds at full speed. A theft of that size is a large flow to a new destination. A rule can stop it, and a log can show it.

## Why the firewall moved

There are three places to stand, and each has a price:

| Place | What it sees | What is missing |
|:------|:-------------|:----------------|
| Perimeter | The front door | Everything between two servers |
| Agent on the GPU server | That machine | Independence: it uses the host's CPU and memory, and dies with the host |
| Network card | All that crosses the card, also to the next server | Traffic that takes another way |

The perimeter firewall stays. It is the right place for the front door. The agent has two problems: it spends the machine that the customer sells, and whoever owns the host also owns the agent.

The card avoids both. It stands in the path and outside the workload. It has one clear limit: it sees only what crosses it. So when a customer says "our KV cache", ask which card carries it. Some designs send it over the fast network of the GPUs instead, and then no firewall on this card sees it.

<div class="lecture-visual"><img src="/static/lecture_assets/af_three_places.png" alt="Three numbered paths and the places that see them. Path 1 runs from clients through the perimeter firewall to the card of server A. Path 2 runs from the card of server A over the data center network to the card of server B. Path 3 joins the GPUs of both servers over the GPU fabric, past both firewalls."><div class="vis-caption">Follow the numbers. Path 1 is the front door, path 2 is one server to the next, path 3 is the GPU fabric. Only the card sees both 1 and 2.</div></div>

Two other ideas come up in meetings. An access list on a switch keeps no connection state and knows no identity. A mirror port can watch but cannot block.

> **Security angle:** Draw the four paths on a whiteboard and ask the customer to name the control on each. The front door usually has an answer. East-west and outbound traffic often have none. Then ask what the log would show if one GPU server opened SSH to another tonight.

<!-- next callout -->

> **Takeaway:** A perimeter firewall guards the front door of an AI factory. The next server and the way out need a control inside, and the network card is already in that path.

# The Factory in Ten Floors

A customer says: "We are building an AI factory. Can you secure it?" Before you answer, find out which part they mean. An AI factory is a data centre whose product is tokens, and you can read it as a building with ten floors. Electricity comes in at the bottom, tokens leave at the top.

## What each floor does, and how it slows the tokens

Every floor has one job, and each can be the bottleneck that holds back the rest.

| Floor | Its job | When it is the bottleneck |
|:--|:--|:--|
| 10 User | Sends a question, gets tokens | Demand comes in peaks |
| 9 Model | Writes the reply | A larger model writes more slowly |
| 8 Software | Queues, batches and schedules requests | Small batches leave GPUs half idle |
| 7 Networking | Keeps thousands of chips in step | Chips wait for each other |
| 6 Storage | Holds weights and data that are not in use | A new server waits for its model |
| 5 Servers | Racks of GPUs that do the arithmetic | Too few GPUs, or too little memory |
| 4 Cooling | Carries almost every watt out again as heat | Hot chips slow down |
| 3 Building | Shell, floor space, physical security | No room for heavier racks |
| 2 Delivery | Steps the voltage down for the building | Transformers arrive years late |
| 1 Generation | Power plants, turbines, reactors | No free power in the region |

This is also a way to listen. "The GPUs are healthy but we get fewer tokens than planned" is not a GPU question. It points to the software, the network, the storage or the cooling.

## The money sits on three floors

An estimate by Bernstein puts one gigawatt of AI capacity at [about 35 billion dollars](https://www.investing.com/news/stock-market-news/how-much-does-a-gw-of-data-center-capacity-actually-cost-4314046) (November 2025). How its lines fit the floors is our reading.

- **Servers** take about 42%: 39% for the GPUs and 3% for the CPUs beside them.
- **Delivery** takes close to a third: generators, transformers and the batteries that bridge a power failure.
- **Networking** takes about 13%, cooling 4%, storage 1 to 1.5%.

The estimate has no line for the power plant, the software or the model. A small share does not mean a small role. Cooling is 4% of the bill, and without it today's top racks do not run at all. The next step, "The Bill and the Power", opens this bill line by line.

## Each floor has a different owner

You will rarely meet one person who runs all ten floors. The two lowest belong to the energy side: utilities, grid operators and the contractors who build the substation. Floors 3 and 4 belong to the facility team, with controllers and sensors that an IT department may never have scanned. Floors 5 to 7 belong to the infrastructure team. Floors 8 and 9 belong to the people who run the model service.

<div class="lecture-visual"><img src="/static/lecture_assets/af_floor_owners.png" alt="Table of the ten floors with bars for the share of the bill and brackets for the owner. Networking 13%, storage 1 to 1.5% and servers 42% belong to the infrastructure team, cooling 4% and the building to the facility team, delivery at close to a third and generation to the energy side, model and software to the model service team."><div class="vis-caption">The two long bars have different owners: servers belong to the infrastructure team, delivery to the energy side. Shares from the Bernstein estimate, matched to the floors by us.</div></div>

In a company that rents its GPUs, most of these floors belong to the provider. The customer keeps the top: the users, the prompts, the keys and the data it sends. So ask early: which floors do you run yourself?

> **Security angle:** Attackers do not need to reach the model. Building controllers often speak BACnet (UDP 47808) or Modbus (TCP 502), and neither protocol asks for a login in its basic form. The management controllers of servers answer on their own port. Someone who stops the cooling stops the tokens. Ask who can reach each floor over the network, and from where.

<!-- next callout -->

> **Takeaway:** An AI factory is ten floors that turn electricity into tokens. Ask which floors the customer runs, because each has its own bottleneck, its own owner and its own way in.

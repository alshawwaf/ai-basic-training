# Stage 5: AI Factories

Stages 1 to 4 showed how models learn and how they answer. This stage goes to the place where the answers are made. An AI factory is a data centre whose product is tokens. You see what happens inside one, what it costs, and where its firewall stands.

You need no lab equipment and write no code. Every lesson runs in the browser.

## What you can do afterwards

- Explain training, inference and the token loop with one picture.
- Follow one question through the factory, and say where the money, the power and the time go.
- Say what a DPU is: a network card with its own computer, on which a firewall can run.
- Tell a customer what the AI Factory Firewall inspects, and what it does not see.

## The three lessons

2 hours 45 minutes together. Take them in this order, because each one continues where the last one ends.

| Lesson | The question it answers | Time |
|:--|:--|:--|
| 5.1 [The Token Machine](01_the_token_machine/README.md) | How does a model learn and answer, and why does it need many GPUs? | 45 min |
| 5.2 [Inside the AI Factory](02_inside_the_ai_factory/README.md) | What happens between the power plant and the answer? | 60 min |
| 5.3 [Protecting the AI Factory](03_protecting_the_ai_factory/README.md) | Why did the firewall move onto the network card, and how is it managed for many tenants? | 60 min |

## What it builds on

| You know from | It comes back as |
|:--|:--|
| Weights and training (stage 3) | The knobs of the token machine, which you train yourself |
| Tokens and next-token prediction (lesson 4.1) | One pass through the model for every new token |
| Types of LLMs (lesson 4.1) | A model of expert groups, which stores more than it calculates with |

Lesson 5.3 also expects Check Point basics: policy, SmartConsole, SIC and Software Blades.

This stage has no project. Each lesson ends with a quiz, and what you learn here returns in the last lesson of the course, where you talk to a customer who builds an AI factory.

> **Note:** Many figures are prices, estimates and product facts from 2025 and 2026. The lessons name their sources. Check a figure again before you quote it to a customer.

## Where to go from here

- **Start:** [The Token Machine](01_the_token_machine/README.md)
- **Next stage:** [Stage 6: CP AI Security](../stage5_cp_ai_security/README.md), about the people, applications and agents that use the models
- **Previous stage:** [Stage 4: Generative AI](../stage4_genai/README.md)

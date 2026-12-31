# Rules, Limits and Questions

"What would the policy look like?" is the first question of a network engineer. "What does it not do?" is the first question of an architect. This step prepares you for both: one rule idea for each threat, and the limits that you name yourself.

## One rule idea for each threat

The four threats need four different ways to write a rule.

- **Front-door abuse: a short list.** Clients may reach the inference ports and nothing else. SSH from clients gets its own drop rule. The cleanup rule would drop it too, but a named rule leaves a line in the log that says what was attempted.
- **Lateral movement: watch first.** Accept and log server-to-server traffic, then make the rule stricter.
- **A poisoned or stolen model: one direction.** Servers may pull from the model repository. The repository may not open a connection. The firewall is stateful, so the replies to a pull still pass.
- **Data leaving: a list of places.** GPU nodes may reach named networks. Everything else is dropped, including places you did not think of.

At the end stands a cleanup rule that drops and logs. Set its action yourself and check it, because a default can surprise you.

## From day one to a strict policy

A strict east-west rule on the first day is a guess. If the guess is wrong, the service stops, and the project loses its friends. Work in three phases instead:

1. **Record.** Accept and log for two to four weeks, so that a model rollout and a monthly job are both in the picture. The period is our advice, not a product rule.
2. **Name.** Turn what you saw into rules: prefill to decode on these ports, nodes to storage on those. Keep the wide rule below them.
3. **Close.** When the wide rule matches almost nothing, look at what is left. Then change its action to drop.

<div class="lecture-visual"><img src="/static/lecture_assets/af_policy_phases.png" alt="Three states of one rulebase. Record: a wide server-to-server rule accepts and logs, above the cleanup rule. Name: two named rules, prefill to decode and nodes to storage, stand above the wide rule. Close: the same rules, but the wide rule now drops. A bar shows the traffic of the wide rule shrinking to almost nothing."><div class="vis-caption">The wide rule keeps its place and changes only its action. The bars below show how its traffic shrinks as named rules take over; they are a sketch, not a measurement.</div></div>

Set a date for phase three on the first day. An "accept and log" rule without a date stays for years.

Write the rules with labels where pods come and go. A rule that holds an old address does not fail loudly. A client request falls through to the cleanup rule, and the customer calls it an outage.

> **Note:** Labels have a possible price. Identities reach the gateways through Identity Awareness, and hardware acceleration needs the Firewall as the only blade. We conclude from these two rules that labels cost the acceleration. Confirm it for the design in sk184795.

## Three limits to name yourself

- **The GPU fabric.** GPU-to-GPU traffic does not cross this card. Check Point's product page says so too.
- **Bypassed traffic.** What Traffic Selection sends past the firewall is neither inspected nor logged.
- **The meaning of a prompt.** The firewall allows port 8000. Whether the text inside tries to trick the model is a question for another layer. The next stage, CP AI Security, covers it in the lesson AI Guardrails.

The last point is a bridge, not a gap. Check Point describes five layers for an AI factory: the AI applications, the perimeter, the host level on the DPU, threat detection, and the containers. The firewall on the card is the third.

## How to answer in the room

Strong answers have the same shape: the short answer first, then one reason, then what you will check. Take "Does it secure my GPU interconnect?". You say: "No. That traffic never crosses the card. Let us look at which flows do, starting with your storage."

For figures you cannot support, offer a test. "It costs no GPU cycles, because it runs on the card" is a fact. "It costs two percent" is an invention, unless you have the source with you.

> **Security angle:** An attacker with a foothold on a GPU node will use HTTPS to an unknown server, because it looks normal. The rule for data leaving looks at the destination, not at the port. Ask the customer for the list of places a GPU node must reach. If nobody has that list, writing it is the first useful result of your project.

<!-- next callout -->

> **Takeaway:** Start with a policy that records, set a date to make it strict, and say the limits before the customer finds them.

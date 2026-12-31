# AI Red Teaming, the Product

You can run a campaign by hand once. A customer who changes the prompt weekly needs it weekly. **Check Point AI Red Teaming** automates the scan. It came with the company Lakera, whose purchase was [announced in September 2025](https://www.checkpoint.com/press-releases/check-point-acquires-lakera-to-deliver-end-to-end-ai-security-for-enterprises/).

## What it is, and its status

There are two forms: an [automated scan and a service with experts](https://docs.lakera.ai/introduction). This is how a scan runs:

1. **Connect a target.** That is a model alone, or your own agent behind an address. For an agent inside your network, a small runner [connects out](https://docs.lakera.ai/docs/red/creating-a-target) to the service.
2. **Check the profile.** The product explores the target and writes down what it may and may not do. You correct this.
3. **Choose objectives.** A basic scan has [23](https://docs.lakera.ai/docs/red/attack-coverage): 4 for security, 8 for safety, 11 for responsible use. You can [add your own](https://docs.lakera.ai/docs/red/custom-objectives).
4. **Read the results.** Each one has the full conversation, a score from 0 to 5 and an explanation. [From 3 on](https://docs.lakera.ai/docs/red/quickstart), the attack counts as successful.

> **Warning:** The press release of [23 March 2026](https://www.checkpoint.com/press-releases/check-point-launches-ai-defense-plane-to-secure-the-agentic-enterprise-at-scale/) lists the product as "Limited release". On 30 December 2026 neither the [product page](https://www.checkpoint.com/ai-security/ai-red-teaming/) nor the documentation named a status, and the quick start asks for an account with Red access enabled. Do not call it generally available before you have checked.

## The label is not the verdict

The **risk score** is the share of attacks that succeeded, over the whole scan. Up to 25% is called Low, up to 50% Medium, up to 75% High, and above that Critical ([documentation](https://docs.lakera.ai/docs/red/interpreting-results)). Look at what this formula does when all four security objectives are broken and everything else holds.

<div class="lecture-visual"><img src="/static/lecture_assets/rt_score_mix.png" alt="23 bars for the objectives of a basic scan. All 4 security objectives are broken, the 8 for safety and the 11 for responsible use hold. The risk score is 4 of 23, or 17 percent, and the label is Low."><div class="vis-caption">An example of our own, with the same number of attacks for each objective. Open the view by category first.</div></div>

## From a finding to a control

A scan closes nothing. Each finding needs an owner and a change, and the cause decides which one.

<div class="lecture-visual"><img src="/static/lecture_assets/rt_finding_loop.png" alt="A loop: a scan leads to a finding with conversation and cause. From there three arrows lead to a guardrail policy for hostile text, a smaller permission for too much power, and a new prompt or code for an unclear rule. A green line leads back to the scan: retest with the old attacks and new ones."><div class="vis-caption">The green line back to the scan is the part that projects forget, and the only one that shows whether the change worked.</div></div>

- **Hostile text got in:** a policy in AI Guardrails. The documentation [maps findings to detectors](https://docs.lakera.ai/docs/red/guard-integration) and advises to start strict, at L4, where a scan found something.
- **The agent could do too much:** take the permission away, or ask a person before the action. No wording gets round a missing right.
- **The rule was unclear, or a secret stood in the prompt:** change the prompt. It is the weakest of the three.

Then repeat the scan. The product [compares two scans](https://docs.lakera.ai/docs/red/interpreting-results) side by side, and it can run in the [build pipeline](https://docs.lakera.ai/docs/red/sdk-how-tos/run-scans-in-ci-cd) before each release. Test the honest questions again too: a guardrail that blocks customers is a new problem.

## Limits you name yourself

- **It finds, it does not protect.** Between two scans, only a control at runtime helps.
- **The default objectives attack directly.** Orders hidden in tool results need [more setup](https://docs.lakera.ai/docs/red/indirect-attacks): tracing in the agent and objectives of your own.
- **An automatic evaluator scores.** It can be wrong, so a person reads the important conversations.
- **A clean scan proves little about new attacks.**
- **It receives data.** Prompts, answers and scores are [stored in the US or the EU](https://docs.lakera.ai/docs/red/data-shared).

## Three questions a customer asks

**"Can we not use a free tool?"** Yes, and it is a good start. What you pay for is attacks that fit your application, updates, reports and somebody to call.

**"Will you find everything?"** No. We show which attacks work today, how often, and what we did not test.

**"We have AI Guardrails already. Why test?"** To know what still gets through, and whether the application sends every text to the check. A scan with the guardrail and one without it answers both.

> **Security angle:** The scanner needs a login to the customer's agent and gets working attacks as a result. Treat both as sensitive: a test account with few rights, a named list of readers, and a date on which the account is closed.

<!-- keeps the two boxes apart -->

> **Takeaway:** AI Red Teaming shows where the application breaks, a control closes it, and the retest proves it. Sell all three together, and never the label alone.

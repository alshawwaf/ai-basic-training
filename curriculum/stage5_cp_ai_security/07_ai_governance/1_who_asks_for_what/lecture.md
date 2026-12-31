# Who Asks for What

A CISO forwards you an email: "Are we compliant with NIST, ISO, ATLAS and the AI Act?" Four names in one sentence, and they are four different kinds of thing. One can bring a fine, one ends in a certificate, one is free advice, and one is a list of attacks. Sort them first, and half of the question answers itself.

## Four kinds of document

The picture sorts the names by two questions: how binding is it, and how technical?

<div class="lecture-visual"><img src="/static/lecture_assets/gov_force_and_detail.png" alt="Four boxes on a falling line. At the top left the EU AI Act, a law with fines. Then ISO/IEC 42001, a standard with a certificate. Then the NIST AI RMF, a voluntary framework. At the bottom right ATLAS and OWASP, catalogues without a duty."><div class="vis-caption">The more binding a document is, the less it says about technology. A drawing for orientation, not a measurement.</div></div>

| Document | Kind | Who uses it, and for what |
|:--|:--|:--|
| [EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng) | Law | Authorities, to judge a single AI system by its risk |
| [ISO/IEC 42001](https://webstore.iec.ch/en/publication/90574) | Standard | Auditors, to certify how a company manages AI |
| [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) | Framework | Risk teams, to organise their work |
| [MITRE ATLAS](https://atlas.mitre.org/) | Catalogue | Security teams, to plan tests and detections |
| [OWASP Top 10](https://genai.owasp.org/top-10-for-llm-applications-2026/) | Catalogue | Builders, to avoid the main mistakes |

You know the pattern from your own field. The GDPR is a law, ISO/IEC 27001 ends in a certificate, the NIST Cybersecurity Framework is voluntary, and MITRE ATT&CK describes attackers.

## What each one can and cannot do

**The EU AI Act** reaches beyond the EU. Article 2 also covers a provider in Texas that sells into the Union, and a company elsewhere if the output of its AI is used there. The next step looks at it closely.

**ISO/IEC 42001**, published in December 2023, asks for a management system: a policy, roles, risk assessments, internal audits. An independent body can audit it, and since 2025 a separate standard, [ISO/IEC 42006](https://www.iso.org/standard/42006), sets rules for those bodies. The certificate says that the company manages AI. It does not say that a certain chatbot is safe.

**The NIST AI RMF** is meant for [voluntary use](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf). A profile from July 2024 adds the [risks of generative AI](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence). "Certified to NIST" is a sentence to question politely.

**ATLAS and the OWASP lists** hold no duties. They give a test team something better than its own imagination.

> **Note:** On 9 December 2026 NIST published a [draft of version 2.0](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.2400-101.ipd.pdf), open for comments until 8 February 2027. It writes "super intelligence (SI)" where version 1.0 wrote AI, so you may meet it as the SI RMF. The four functions stay. Until the final text appears, version 1.0 is the one to quote.

## Two more laws you may meet

**DORA** covers the IT risk of banks, insurers and their IT suppliers in the EU, [since 17 January 2025](https://www.eiopa.europa.eu/digital-operational-resilience-act-dora_en). It is not a law about AI. But when a bank buys an AI service, it buys an IT service, and its supplier questions reach you too.

**South Korea's AI Basic Act** is in force [since 22 January 2026](https://www.korea.net/NewsFocus/policies/view?articleId=286183). Fines wait for a grace period of at least one year. Other countries have rules or drafts of their own, so ask an international customer where they sell.

This page is orientation, not legal advice. Which law applies to a company is a question for its lawyer.

> **Security angle:** The sender of the question tells you what to bring. An authority or its lawyer wants records for one system. An auditor wants proof that a process runs. A customer's purchasing team sends a questionnaire and accepts a certificate. A red team wants technique numbers, such as AML.T0051 for prompt injection. The wrong paper costs you a week.

<!-- -->

> **Takeaway:** A law can fine you, a standard can certify you, a framework can guide you, and a catalogue can warn you. Ask which of the four the customer means.

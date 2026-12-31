<div align="center">

# AI Basic Training

### A hands-on AI & machine-learning curriculum taught entirely through real cybersecurity scenarios, delivered as an interactive Flask portal.

Part of the [Dev Hub](https://github.com/alshawwaf/dev-hub) ecosystem — deploy the whole suite with [ubuntu-dokploy-ai](https://github.com/alshawwaf/ubuntu-dokploy-ai).

[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Portal-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-Classic%20ML-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow--CPU-Neural%20Networks-FF6F00?logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-Transformers-FFD21E?logo=huggingface&logoColor=black)](https://huggingface.co/)
[![Docker](https://img.shields.io/badge/Docker-one%20command-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

**6 stages · 28 lessons · 74 exercises · 4 capstone projects**

<img src="ops/assets/portal_home_dark.png" alt="Home page of the portal in the dark theme: the program title, the first lesson and a ring that shows the progress through the six stages" width="100%">

</div>

---

## Overview

Most AI material is either too abstract for engineers who need to *ship* or too shallow to explain what's actually happening. This curriculum is the middle path: every concept is taught through a working security example — phishing URLs, packet classification, intrusion detection, malware visualisation, RAG over a CVE corpus — and every lesson produces code you run, break, and modify.

The delivery vehicle is an interactive Flask portal. Each lesson is a guided, browser-based flow (explore → read → build → compare → reflect) with live server-side code execution, real matplotlib visualisations, per-browser progress tracking, and a settings page for the look and the home layout. Nobody signs in. It is also the technical core of the internal AI Ninja Program, a cohort-based training track for security architects and engineers — the `ops/` and `docs/` trees ship the facilitator guides, assessments, and program materials to run it as a cohort.

## Features

| | |
|---|---|
| **Interactive portal** | Flask web app that turns each lesson into a guided, browser-based experience — numbered step rail, lecture panels, live code execution, and per-lesson quizzes. |
| **Listen** | Every lecture and lab guide can be read aloud by the browser's own voice: play and pause, one paragraph back or on, five speeds, a choice of English voices. The sentence and the word being read are marked, and the page follows the voice with a slow scroll until the learner scrolls away. Code and tables are not read. |
| **28 lessons, 6 stages** | Classic ML → Intermediate ML → Neural Networks → Generative AI → AI Factories → Check Point AI Security. Every step has a page to explore, a lecture and a question to reflect on. The lessons of stages 1 to 4 add labs with a reference solution. |
| **Live, sandboxed execution** | Run reference solutions in the browser; stdout, errors, and generated plots stream back to the panel. Only `solution_*.py` files under `curriculum/` run, in a subprocess with output caps and a 120 s timeout. |
| **4 capstone projects** | End-of-stage projects on real security data: phishing classifier, intrusion detector, packet classifier, security RAG assistant. |
| **Multi-provider Gen AI** | Stage 4 scripts work with Claude, OpenAI, Gemini, or local Ollama — pick whichever key you have. |
| **Progress & bookmarks** | Server-side SQLite store keyed by a per-browser token; visited steps and bookmarks survive cache clears. |
| **Facilitator-ready** | 26 delivery guides, stage-gate assessments, a customer-demo kit, and program-ops docs for running the curriculum as a cohort. |

## Curriculum

Six stages, ordered by difficulty and tier. Stages 1 to 4 each end with a capstone project. Stage 5 runs in the browser alone. Stage 6 ends the course with a rehearsed customer demo.

| Stage | Focus | Lessons | Capstone | Tier |
|---|---|---|---|---|
| **1 · Classic ML** | Linear & logistic regression, decision trees, model evaluation | 5 | Phishing URL Classifier | Foundations |
| **2 · Intermediate ML** | Feature engineering, Random Forests, clustering, cross-validation | 4 | Network Intrusion Detector | Foundations |
| **3 · Neural Networks** | Neurons → Keras → CNNs → hyperparameter tuning (NumPy-first, then framework) | 4 + 8 foundations | Malicious Packet Classifier | Practitioner |
| **4 · Generative AI** | Tokenisation, embeddings, attention, LLM APIs, RAG | 4 | Security Analyst Assistant (RAG) | Ninja |
| **5 · AI Factories** | The token machine, the inside of an AI factory, the firewall on the DPU | 3 | — | Ninja |
| **6 · Check Point AI Security** | Workforce AI, guardrails, MCP agent security, positioning | 4 | Customer Demo Rehearsal | Ninja |

The folders keep the names they were created with: stage 5 is in `curriculum/stage6_ai_factories/`, stage 6 in `curriculum/stage5_cp_ai_security/`.

<details>
<summary><strong>Stage 1 — Classic Machine Learning</strong></summary>

| # | Lesson | What you learn |
|---|---|---|
| 1.1 | [What is Machine Learning?](curriculum/stage1_classic_ml/01_what_is_ml/README.md) | The ML workflow — loading data, exploring features, class balance |
| 1.2 | [Linear Regression](curriculum/stage1_classic_ml/02_linear_regression/README.md) | Predicting continuous values — response time from traffic load |
| 1.3 | [Logistic Regression](curriculum/stage1_classic_ml/03_logistic_regression/README.md) | Binary classification — phishing vs. legitimate URLs |
| 1.4 | [Decision Trees](curriculum/stage1_classic_ml/04_decision_trees/README.md) | Interpretable rule-based splits — traffic as threat or benign |
| 1.5 | [Model Evaluation](curriculum/stage1_classic_ml/05_model_evaluation/README.md) | Precision, recall, F1, ROC AUC — why accuracy alone misleads |

**Capstone:** [Phishing URL Classifier](curriculum/stage1_classic_ml/project/phishing_detector.py) — feature extraction through training and evaluation on a phishing dataset.

</details>

<details>
<summary><strong>Stage 2 — Intermediate ML</strong></summary>

| # | Lesson | What you learn |
|---|---|---|
| 2.1 | [Feature Engineering](curriculum/stage2_intermediate/01_feature_engineering/README.md) | Extracting numerical signals from raw firewall and NetFlow logs |
| 2.2 | [Random Forests](curriculum/stage2_intermediate/02_random_forests/README.md) | Ensembles of trees — malware vs. benign file classifier |
| 2.3 | [k-Means Clustering](curriculum/stage2_intermediate/03_clustering_anomaly/README.md) | K-Means to surface anomalous connections — no labels required |
| 2.4 | [Cross-Validation & Overfitting](curriculum/stage2_intermediate/04_overfitting_crossval/README.md) | Why models fail in production — k-fold CV, bias-variance tradeoff |

**Capstone:** [Network Intrusion Detector](curriculum/stage2_intermediate/project/intrusion_detector.py) — trained and evaluated on KDD Cup-style connection data.

</details>

<details>
<summary><strong>Stage 3 — Neural Networks</strong></summary>

**Phase 1 — from scratch with NumPy** ([foundations/](curriculum/stage3_neural_networks/foundations/)): eight scripts that build a network piece by piece — single neuron → layer → dot-product vectorisation → layers as classes → ReLU → softmax → cross-entropy loss → full forward pass.

**Phase 2 — Keras and real security data:**

| # | Lesson | What you learn |
|---|---|---|
| 3.1 | [First Neural Network in Keras](curriculum/stage3_neural_networks/01_first_neural_network/README.md) | Rebuild the NumPy network in Keras in ~10 lines |
| 3.2 | [Deeper Networks & Dropout](curriculum/stage3_neural_networks/02_dropout_regularisation/README.md) | Dropout, batch norm, early stopping — prevent memorisation |
| 3.3 | [Convolutional Neural Networks](curriculum/stage3_neural_networks/03_convolutional_networks/README.md) | CNNs applied to malware binary visualisation |
| 3.4 | [Hyperparameters & Tuning](curriculum/stage3_neural_networks/04_hyperparameter_tuning/README.md) | Learning rate, batch size, architecture — systematic search |

**Capstone:** [Malicious Packet Classifier](curriculum/stage3_neural_networks/project/packet_classifier.py) — a neural network trained on packet feature vectors.

</details>

<details>
<summary><strong>Stage 4 — Generative AI</strong></summary>

| # | Lesson | What you learn |
|---|---|---|
| 4.1 | [How LLMs Work](curriculum/stage4_genai/01_how_llms_work/README.md) | Tokenisation, embeddings, attention — pure NumPy, no API key |
| 4.2 | [HuggingFace Pre-trained Models](curriculum/stage4_genai/02_huggingface/README.md) | Zero-shot classification, sentence embeddings, semantic search |
| 4.3 | [Working with LLM APIs](curriculum/stage4_genai/03_llm_api/README.md) | System prompts, structured JSON output, multi-turn conversation |
| 4.4 | [Retrieval-Augmented Generation](curriculum/stage4_genai/04_rag/README.md) | Document chunking, vector retrieval, full RAG pipeline |
| 4.5 | [Tool Calling and Agents](curriculum/stage4_genai/05_agents/README.md) | A tool call, the agent loop, a small MCP server, memory, several agents |

**Capstone:** [Security Analyst Assistant](curriculum/stage4_genai/project/security_assistant.py) — interactive Q&A over a curated corpus of CVEs, threat reports, and runbooks. Every Stage-4 script routes through [`llm_client.py`](curriculum/stage4_genai/llm_client.py) (Claude / OpenAI / Gemini / Ollama).

</details>

<details>
<summary><strong>Stage 5 — AI Factories</strong></summary>

| # | Session | What you learn |
|---|---|---|
| 5.1 | [The Token Machine](curriculum/stage6_ai_factories/01_the_token_machine/README.md) | Training, inference and the token loop in one picture, and why a model needs many GPUs |
| 5.2 | [Inside the AI Factory](curriculum/stage6_ai_factories/02_inside_the_ai_factory/README.md) | One question followed through the factory: where the money, the power and the time go |
| 5.3 | [Protecting the AI Factory](curriculum/stage6_ai_factories/03_protecting_the_ai_factory/README.md) | What a DPU is, what the firewall on it inspects, and how it is managed for many tenants |

No lab equipment is needed. Every session runs in the browser.

</details>

<details>
<summary><strong>Stage 6 — Check Point AI Security</strong></summary>

| # | Session | Hands-on |
|---|---|---|
| 6.1 | [Workforce AI Security](curriculum/stage5_cp_ai_security/01_workforce_ai_security/README.md) | Dashboard exploration, policy design |
| 6.2 | [AI Guardrails](curriculum/stage5_cp_ai_security/03_ai_guardrails/README.md) | [ai-guardrails-demo](https://github.com/alshawwaf/ai-guardrails-demo) |
| 6.3 | [AI Agent Security + MCP](curriculum/stage5_cp_ai_security/02_ai_agent_security/README.md) | [cp-agentic-mcp-playground](https://github.com/alshawwaf/cp-agentic-mcp-playground) (private, ask for access) |
| 6.4 | [Testing and Red Teaming AI](curriculum/stage5_cp_ai_security/05_ai_red_teaming/README.md) | Evaluation and red team planning in the browser |
| 6.5 | [Attackers and Defenders with AI](curriculum/stage5_cp_ai_security/06_attackers_and_defenders/README.md) | Deepfake and SOC exercises in the browser |
| 6.6 | [AI Governance and Law](curriculum/stage5_cp_ai_security/07_ai_governance/README.md) | Classify AI uses, build an AI inventory |
| 6.7 | [Positioning Check Point AI Security](curriculum/stage5_cp_ai_security/04_positioning_cp_ai/README.md) | Customer demo rehearsal |

</details>

## Screenshots

The portal is dark by default and has a light theme. The picture at the top of this page is the home page in the dark theme.

<table>
  <tr>
    <td width="50%"><img src="ops/assets/portal_home_light.png" alt="Home page of the portal in the light theme"><br><sub><b>Home page, light theme</b></sub></td>
    <td width="50%"><img src="ops/assets/portal_stage_page.png" alt="Page of the stage AI Factories with its three lessons"><br><sub><b>A stage page</b> with its lessons and progress</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="ops/assets/portal_lesson_step.png" alt="The step Class Balance of lesson 1.1: a slider removes samples of one digit and a bar chart shows the imbalance"><br><sub><b>A lesson step:</b> explore, read, build, compare, reflect</sub></td>
    <td width="50%"><img src="ops/assets/portal_answer_dialog.png" alt="Dialog with the answer of a guess: the digit that was shown and the 64 numbers the model receives"><br><sub><b>The answer of a guess</b> opens over the page</sub></td>
  </tr>
</table>

## Quick start

```bash
git clone https://github.com/alshawwaf/ai-basic-training.git
cd ai-basic-training
docker-compose up --build
```

Then open **http://localhost:5545** (Compose publishes the container's port 5000 on host port 5545).

<details>
<summary><strong>No Docker? Run it with a venv instead.</strong></summary>

```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r portal/requirements.txt
cd portal && python app.py
```

In this mode the app binds **http://localhost:5000**.

</details>

> **Settings:** `/settings` lets each visitor pick dark or light, the home layout (stages or neuron map) and clear their progress. The choices are kept in the visitor's browser; there is no sign-in.

## Deployment

AI Basic Training deploys automatically as part of the [Dev Hub](https://github.com/alshawwaf/dev-hub) suite provisioned by [ubuntu-dokploy-ai](https://github.com/alshawwaf/ubuntu-dokploy-ai), reachable at **learn.\<your-domain\>** behind Traefik. Dokploy builds the image straight from the [`Dockerfile`](Dockerfile) — a multi-stage build that runs Gunicorn (4 workers, 180 s timeout) as a non-root `ninja` user. The [`docker-compose.yml`](docker-compose.yml) in this repo is the reference stack for local runs and mirrors the hardening applied in production (read-only root filesystem, `cap_drop: ALL`, `no-new-privileges`, CPU/memory limits) with a named volume holding the SQLite progress DB.

The portal is designed to be embedded in the Dev Hub desktop: `PORTAL_FRAME_ANCESTORS` (or, by default, an auto-derived `frame-ancestors` CSP scoped to the parent domain) lets a sibling app such as `hub.<domain>` iframe it while every other origin is refused.

## Configuration

All configuration is via environment variables — none are required to run locally.

| Variable | Default | Purpose |
|---|---|---|
| `PORTAL_DB_PATH` | `portal/portal.db` | SQLite file for per-user progress. Compose points this at the `/data` volume. |
| `PORTAL_HOME_VIEW` | `cards` | Home layout a visitor sees before choosing one on the settings page: `cards` or `neuron`. |
| `PORTAL_FRAME_ANCESTORS` | auto-derived from host | CSP `frame-ancestors` override controlling who may iframe the portal. |
| `PORTAL_ASK_NAME` | off | Set to `1` to ask first-time visitors for a display name. Off, learners go straight to the training and progress stays in their browser. |
| `MPLBACKEND` | `Agg` | Matplotlib backend — headless figure rendering. |
| `AI_GUIDES_DIR` | Windows lab path | Directory of the lab-guide PDFs of stage 6 served via `/api/pdf-guide`. Override per host. |

**Stage-4 Gen AI scripts** read a provider key at runtime (any one): `ANTHROPIC_API_KEY` (Claude), `OPENAI_API_KEY`, `GOOGLE_API_KEY` (Gemini), or `OLLAMA_MODEL` (local Ollama, no key). Set it in your own terminal and start the script there: the portal's Run button never passes a key on. Without one, Stage 4's API/RAG exercises fall back to instructions on which key to set; the rest of the curriculum needs no keys.

## Tech stack

- **Backend:** Python 3.11, Flask, Gunicorn; SQLite for progress; `markdown` + `xhtml2pdf` for lecture/PDF rendering.
- **ML / data:** NumPy, pandas, scikit-learn, matplotlib, seaborn.
- **Deep learning:** TensorFlow-CPU (Keras); PyTorch (CPU) for the transformer stack.
- **Gen AI / NLP:** Hugging Face `transformers`, `sentence-transformers`; pluggable Claude / OpenAI / Gemini / Ollama clients.
- **Frontend:** server-rendered Jinja2 templates, vanilla CSS/JS (dark/light themes, gradient-mesh accents), no build step.
- **Packaging:** multi-stage Docker image, hardened `docker-compose.yml`.

## Development

The portal auto-discovers lessons. To add an interactive lesson:

1. Create `portal/lessons/<folder>/` with an `__init__.py` that defines a Flask `Blueprint` named `bp`.
2. Add step templates under `portal/lessons/<folder>/templates/<lesson_id>/`.
3. Register it in `portal/config.py` by adding the lesson entry with `has_app: True`.
4. Restart — `app.py` mounts the Blueprint at `/lesson/<lesson_id>` on startup.

Repo layout:

| Path | Purpose |
|---|---|
| `portal/` | Flask app — `app.py` (routes, content + run APIs), `config.py` (curriculum), `runner.py` (sandboxed executor), `users.py` (SQLite progress), `site_settings.py` |
| `portal/lessons/` | 24 lesson Blueprints, one per session |
| `portal/static/` · `portal/templates/` | CSS/JS, lecture assets · Jinja2 templates |
| `curriculum/` | Course content — Markdown lectures, `handson.md` exercises, `solution_*.py` references, capstone projects, Stage-4 security corpus |
| `ops/` | Non-technical program materials — facilitator guides, assessments, demo kit, program ops |
| `docs/` | Planning documents — syllabus, blueprint, exec summaries |

## Program documents

| Document | Description |
|---|---|
| [Program Syllabus](docs/PROGRAM_SYLLABUS.md) | Multi-week schedule, tier system, assessment gates |
| [Ninja Program Blueprint](docs/NINJA_PROGRAM_BLUEPRINT.md) | Strategic plan, recommendations, success metrics |
| [Facilitator Guides](ops/facilitator_guides/) | Delivery guides for every lesson except the three on AI Factories |
| [Assessments](ops/assessments/) | Quiz, challenge, review, and capstone rubrics |
| [Stage 0 — AI Positioning](ops/stage0_positioning/) | Non-technical track: landscape, competitors, objections, discovery |
| [Security Corpus](curriculum/stage4_genai/data/) | Curated CVEs, threat-actor profiles, and IR runbooks for the RAG capstone |
| [Customer Demo Kit](ops/demo_kit/) | Packaged demo assistant, presentation script, architecture one-pager |
| [Program Operations](ops/program_ops/) | Welcome packet, recruitment pitch, skills survey, certificates |

## Contributing

Issues and pull requests are welcome — typos, broken links, confusing explanations, or exercises that could be clearer. If you're adapting the curriculum for another domain (financial services, healthcare), open a discussion issue first.

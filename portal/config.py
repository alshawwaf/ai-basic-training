"""
Portal configuration — curriculum structure.

Each stage/lesson is defined here. When a lesson has an interactive Blueprint,
set 'has_app' to True and provide the steps list. The portal auto-discovers
and registers the Blueprint from portal/lessons/<folder>/__init__.py.

The order of this list is the order of the course, and "num" is the number a learner sees.
The ids (s5, s6_01, ...) are part of the addresses and of the progress saved in browsers:
they stay as they are when a stage or lesson moves. Since December 2026 the AI Factories
stage (id s6) is shown as stage 5 and CP AI Security (id s5) as stage 6.
"""

STAGES = [
    {
        "id": "s1",
        "num": 1,
        "title": "Classic ML",
        "desc": "Foundations of machine learning with scikit-learn",
        "tier": "AI Foundations",
        "lessons": [
            {"id": "s1_01", "num": 1, "title": "What is Machine Learning?",
             "desc": "Explore 1,797 handwritten digits, and see why 99% accuracy can mean nothing",
             "folder": "s1_01_what_is_ml", "has_app": True, "minutes": 100,
             "icon": "lesson-what-is-ml"},
            {"id": "s1_02", "num": 2, "title": "Linear Regression",
             "desc": "Predict a number with a straight line, then turn it into an alarm",
             "folder": "s1_02_linear_regression", "has_app": True, "minutes": 90,
             "icon": "lesson-linreg"},
            {"id": "s1_03", "num": 3, "title": "Logistic Regression",
             "desc": "Is this URL phishing? From a probability to a yes or no",
             "folder": "s1_03_logistic_regression", "has_app": True, "minutes": 90,
             "icon": "lesson-logreg"},
            {"id": "s1_04", "num": 4, "title": "Decision Trees",
             "desc": "Train a model that explains every verdict in plain yes or no questions",
             "folder": "s1_04_decision_trees", "has_app": True, "minutes": 90,
             "icon": "lesson-tree"},
            {"id": "s1_05", "num": 5, "title": "Model Evaluation",
             "desc": "Accuracy, precision, recall, ROC and thresholds",
             "folder": "s1_05_model_evaluation", "has_app": True, "minutes": 90,
             "icon": "lesson-eval"},
        ],
    },
    {
        "id": "s2",
        "num": 2,
        "title": "Intermediate ML",
        "desc": "Feature engineering, ensembles, and unsupervised learning",
        "tier": "AI Foundations",
        "lessons": [
            {"id": "s2_01", "num": 1, "title": "Feature Engineering",
             "desc": "Turn raw firewall logs into numbers a model can learn from",
             "folder": "s2_01_feature_engineering", "has_app": True, "minutes": 90,
             "icon": "lesson-features"},
            {"id": "s2_02", "num": 2, "title": "Random Forests",
             "desc": "Many trees, one vote: sort malware from benign files",
             "folder": "s2_02_random_forests", "has_app": True, "minutes": 90,
             "icon": "lesson-forest"},
            {"id": "s2_03", "num": 3, "title": "k-Means Clustering",
             "desc": "Find unusual traffic without a single label",
             "folder": "s2_03_clustering_anomaly", "has_app": True, "minutes": 90,
             "icon": "lesson-cluster"},
            {"id": "s2_04", "num": 4, "title": "Cross-Validation & Overfitting",
             "desc": "Three-way split, bias and variance, k-fold and validation curves",
             "folder": "s2_04_overfitting_crossval", "has_app": True, "minutes": 90,
             "icon": "lesson-overfit"},
        ],
    },
    {
        "id": "s3",
        "num": 3,
        "title": "Neural Networks",
        "desc": "Deep learning from perceptrons to CNNs",
        "tier": "AI Practitioner",
        "lessons": [
            {"id": "s3_01", "num": 1, "title": "First Neural Network in Keras",
             "desc": "Build and train a network in Keras and test it against a baseline",
             "folder": "s3_01_first_neural_network", "has_app": True, "minutes": 120,
             "icon": "lesson-perceptron"},
            {"id": "s3_02", "num": 2, "title": "Deeper Networks & Dropout",
             "desc": "Tame overfitting with dropout and early stopping",
             "folder": "s3_02_dropout_regularisation", "has_app": True, "minutes": 90,
             "icon": "lesson-dropout"},
            {"id": "s3_03", "num": 3, "title": "Convolutional Neural Networks",
             "desc": "Find patterns wherever they appear, from handwritten digits to malware",
             "folder": "s3_03_convolutional_networks", "has_app": True, "minutes": 120,
             "icon": "lesson-cnn"},
            {"id": "s3_04", "num": 4, "title": "Hyperparameters & Tuning",
             "desc": "Learning rate, batch size and network size: what they do and how to search",
             "folder": "s3_04_hyperparameter_tuning", "has_app": True, "minutes": 90,
             "icon": "lesson-tuning"},
        ],
    },
    {
        "id": "s4",
        "num": 4,
        "title": "Generative AI",
        "desc": "LLMs, APIs, RAG, and prompt engineering",
        "tier": "AI Ninja",
        "lessons": [
            {"id": "s4_01", "num": 1, "title": "How LLMs Work",
             "desc": "Tokens, embeddings, attention, and which model fits which job",
             "folder": "s4_01_how_llms_work", "has_app": True, "minutes": 90,
             "icon": "lesson-transformer"},
            {"id": "s4_02", "num": 2, "title": "HuggingFace Pre-trained Models",
             "desc": "Run trained models yourself: sort logs, search by meaning, and check where a model file comes from",
             "folder": "s4_02_huggingface", "has_app": True, "minutes": 105,
             "icon": "lesson-hf"},
            {"id": "s4_03", "num": 3, "title": "Working with LLM APIs",
             "desc": "Call a language model from your own code: prompts, JSON answers, conversations, and which model to choose",
             "folder": "s4_03_llm_api", "has_app": True, "minutes": 105,
             "icon": "lesson-api"},
            {"id": "s4_04", "num": 4, "title": "Retrieval-Augmented Generation",
             "desc": "Let a model answer from your own documents and name its source",
             "folder": "s4_04_rag", "has_app": True, "minutes": 120,
             "icon": "lesson-rag"},
            {"id": "s4_05", "num": 5, "title": "Tool Calling and Agents",
             "desc": "Give a model tools, run the loop yourself and write a small MCP server",
             "folder": "s4_05_agents", "has_app": True, "minutes": 120,
             "icon": "lesson-tool-agents"},
        ],
    },
    {
        "id": "s6",
        "num": 5,
        "title": "AI Factories",
        "desc": "How tokens are made at scale, and how the factory is protected",
        "tier": "AI Ninja",
        "lessons": [
            {"id": "s6_01", "num": 1, "title": "The Token Machine",
             "desc": "A language model as a machine of tubes and knobs, from training to the AI factory",
             "folder": "s6_01_token_machine", "has_app": True, "minutes": 45,
             "icon": "lesson-token-machine"},
            {"id": "s6_02", "num": 2, "title": "Inside the AI Factory",
             "desc": "From the power plant to the token: the building, the request, the bill",
             "folder": "s6_02_inside_ai_factory", "has_app": True, "minutes": 60,
             "icon": "lesson-factory"},
            {"id": "s6_03", "num": 3, "title": "Protecting the AI Factory",
             "desc": "Why the firewall moved onto the network card",
             "folder": "s6_03_protecting_ai_factory", "has_app": True, "minutes": 60,
             "icon": "lesson-dpu"},
        ],
    },
    {
        "id": "s5",
        "num": 6,
        "title": "CP AI Security",
        "desc": "Check Point AI product positioning and demos",
        "tier": "AI Ninja",
        "lessons": [
            {"id": "s5_01", "num": 1, "title": "Workforce AI Security",
             "desc": "Find the AI tools employees use and control what data goes into them",
             "folder": "s5_01_workforce_ai_security", "has_app": True, "minutes": 60,
             "icon": "lesson-workforce"},
            {"id": "s5_03", "num": 2, "title": "AI Guardrails",
             "desc": "Find attacks written in plain language, in the question and in the answer",
             "folder": "s5_03_ai_guardrails", "has_app": True, "minutes": 90,
             "icon": "lesson-guardrails"},
            {"id": "s5_02", "num": 3, "title": "AI Agent Security + MCP",
             "desc": "Agents, MCP servers and the checks around them",
             "folder": "s5_02_ai_agent_security", "has_app": True, "minutes": 120,
             "icon": "lesson-agent"},
            {"id": "s5_05", "num": 4, "title": "Testing and Red Teaming AI",
             "desc": "Measure what a model gets wrong, then attack your own application on purpose",
             "folder": "s5_05_ai_red_teaming", "has_app": True, "minutes": 75,
             "icon": "lesson-red-team"},
            {"id": "s5_06", "num": 5, "title": "Attackers and Defenders with AI",
             "desc": "What AI changes for the attacker, and what it can take over in the SOC",
             "folder": "s5_06_ai_attack_and_defence", "has_app": True, "minutes": 45,
             "icon": "lesson-ai-duel"},
            {"id": "s5_07", "num": 6, "title": "AI Governance and Law",
             "desc": "The EU AI Act, NIST and ISO 42001, and what a customer has to show",
             "folder": "s5_07_ai_governance", "has_app": True, "minutes": 60,
             "icon": "lesson-governance"},
            {"id": "s5_04", "num": 7, "title": "Positioning Check Point AI Security",
             "desc": "Four customer concerns, three demos and the hard questions",
             "folder": "s5_04_positioning_cp_ai", "has_app": True, "minutes": 60,
             "icon": "lesson-positioning"},
        ],
    },
]


def get_all_lessons():
    """Flat list of all lessons with stage info attached."""
    lessons = []
    for stage in STAGES:
        for lesson in stage["lessons"]:
            lessons.append({**lesson, "stage_id": stage["id"], "stage_title": stage["title"], "stage_num": stage["num"]})
    return lessons


def get_lesson(lesson_id):
    """Look up a lesson by its id (e.g. 's1_01')."""
    for stage in STAGES:
        for lesson in stage["lessons"]:
            if lesson["id"] == lesson_id:
                return {**lesson, "stage_id": stage["id"], "stage_title": stage["title"], "stage_num": stage["num"]}
    return None

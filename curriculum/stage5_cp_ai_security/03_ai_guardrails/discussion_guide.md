# Discussion guide: AI Guardrails

Each step of this lesson has an exercise under Build. This page helps you to run them with a group, and adds a debrief and a whiteboard task.

## How to plan the time

The lesson takes 75 minutes with the lab. Ask people to read the first two steps and to design their three attacks before they come. Then you have time for these parts:

| Part | Minutes |
|:--|--:|
| Compare the attacks that people brought | 10 |
| [Lab: attack a protected model](3_hands_on_lab/handson.md) | 50 |
| Lab debrief | 5 |
| [Role-play: "Our system prompt is enough"](4_positioning/handson.md) | 10 |

Give [Choose the policy level](2_how_guardrails_work/handson.md) and the whiteboard as homework, or use them when the lab cannot run. Start the playground yourself on the day before: the first run of the benchmark downloads 738 MB.

## Lab debrief

Collect one line per person on the board: the attack that got through, and the change that did it. Then ask:

1. Which kind of attack was caught least often? Why is it hard to detect?
2. Was a miss caused by the detector or by the policy level?
3. What would you tell a customer who goes live with a public chatbot next week?

Remind the group that a few prompts and one policy make a good discussion, not a product comparison.

## Whiteboard: a secure chatbot with documents

Draw the path of one question on the board, without the last column. The group adds attacks and controls, and you uncover the answers. Time: 15 minutes.

| Stage | What can go wrong | A control |
|:--|:--|:--|
| Question of the user | Injection, personal data | Check of the prompt, optional and early |
| Search in the documents | A poisoned document | Check when a document enters the store |
| Prompt with rules and documents | Hidden instructions | Least access, no secrets in the prompt |
| Answer of the model | Leaked data, harmful text | One check of question and answer |
| Log | Personal data in the log | Masking, short storage |

End with the question "Which of these exist only because of the language model?" The first two attacks and the hidden instructions do. The rest is known from any web application.

## Questions for the end

1. A legal team says "Our disclaimer tells users not to enter sensitive data". What does it achieve, and what not?
2. Explain prompt injection to a CISO in 30 seconds, without a technical word.
3. A customer asks for 100% protection. What do you answer, and what do you offer?

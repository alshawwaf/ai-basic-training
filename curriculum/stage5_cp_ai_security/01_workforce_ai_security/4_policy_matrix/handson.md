# Policy Matrix Builder

You design a policy for a company and defend it. Time: 20 minutes. If a group has time for only one exercise of this lesson, take this one.

## The company

A financial services firm has 500 employees and uses three AI tools:

- **ChatGPT** in the browser, used by marketing, legal and the executives. Half of the users have private accounts.
- **GitHub Copilot** in the code editor, used by 40 developers with a company licence.
- **Claude** in the browser, used by analysts and the compliance team with a company licence.

## Step 1: Fill the clear rows

Copy the table. Start with the two rows that need the least discussion: general questions and credentials. The private account may still get a stricter answer than the others. Use the actions Allow, Detect, Ask, Redact, Prevent and Block.

| Data | ChatGPT, private | ChatGPT, company | Copilot | Claude |
|:--|:--|:--|:--|:--|
| General questions | | | | |
| Credentials | | | | |
| Personal data | | | | |
| Source code | | | | |
| Unpublished figures | | | | |
| Customer emails | | | | |

## Step 2: Fill the rest

Go through the four other rows. For each cell, say aloud what the user does next. If the answer is "takes the phone", think again.

Common mistake: Redact for spreadsheets. Files cannot be redacted, so plan another action for uploads.

## Step 3: Turn two rows into rules

Write two rules in this form, in the order in which they must stand:

| Order | Who | Application | Event | Data | Action |
|:--|:--|:--|:--|:--|:--|
| 1 | Everybody | All chat tools | Prompt, paste, upload | Credentials | Prevent |
| 2 | | | | | |
| 3 | | | | | |

## Step 4: Mark what you must test

Put a star on every cell that depends on a product limit. The data rules are described for chat services, so the whole Copilot column gets a star.

## Check your result

There is no single right matrix. A good one passes these five checks:

- Credentials are stopped in every column.
- The column for private ChatGPT accounts is stricter than the one for company accounts.
- At least one cell uses Ask, and you can name the reason that a user would type.
- No cell uses Redact for files.
- Narrow rules stand above broad rules.

**To discuss:** Where did the group disagree, and was it about risk or about habit? What changes if the firm is a hospital? For which rules would you begin with Detect, and for how many weeks?

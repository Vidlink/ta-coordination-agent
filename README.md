# TA Coordination Agent

Three scheduled AI agents that run the weekly admin of a university teaching team: task reminders, hours collection, and a one-page approval packet for the professor.

Built by [Vidushi Bhadola](https://www.linkedin.com/in/vidushi-bhadola/) with Claude, Google Sheets and Gmail.

> **Status:** built and running on a schedule in test mode, where every email is addressed to me. A live pilot is proposed for the spring 2027 term and depends on the professor's approval. The sample files are entirely fictional; the audit counts below come from a real term, with names removed.

![Example approval packet](examples/monday-approval-packet.png)

## The problem

I was one of about ten TAs on a marketing course. The professor emailed TAs by hand whenever a task came up. Hours arrived in his personal inbox, when people remembered to send them, and he approved payroll from there.

Auditing one term's sign-up sheet (21 tasks) showed the cost of coordinating by hand:

| Finding | Count |
|---|---|
| Tasks with zero sign-ups | 4 |
| Open slots across those tasks | 9 |
| Tasks with more sign-ups than needed | 8 |
| Sign-ups per TA, highest to lowest | 8 to 1 |

## How it works

```mermaid
flowchart LR
    F[Hours form] --> S[(Google Sheet<br/>tasks, roster, hours, config)]
    S --> A1[Agent 1<br/>Daily reminders]
    S --> A2[Agent 2<br/>Friday hours chase]
    S --> A3[Agent 3<br/>Monday packet]
    A1 & A2 & A3 --> M{Mode is LIVE?}
    M -- no --> T[Test inbox only]
    M -- yes --> R[TAs and professor]
    R --> P[Professor approves payroll]
```

| Agent | Runs | What it decides |
|---|---|---|
| [Daily reminders](prompts/1-daily-task-reminders.md) | Every day | Who has a task starting or due, and which upcoming tasks are short of people |
| [Friday hours reminder](prompts/2-friday-hours-reminder.md) | Fridays | Who has yet to log hours; everyone else is left alone |
| [Monday approval packet](prompts/3-monday-approval-packet.md) | Mondays | Which hours look wrong: missing, duplicated, over allocation, a sudden jump, or no matching task |

Each agent is a Claude scheduled task. The prompt is the program: it sets the data ranges, date rules, flag definitions, sending rules and failure behavior.

## Design decisions

- **People keep the judgment calls.** The agents leave grading alone, and payroll approval stays with the professor.
- **Test mode is the default.** Real recipients get email only when the Mode cell says exactly `LIVE`. A blank or mistyped cell stays in test.
- **Read-only access by instruction.** The agents are told never to write to the sheet and to treat cell text as data, so a note typed in a cell should not steer them.
- **No guessing.** A missing pay rate shows as "rate missing". An unreachable sheet means no email goes out.
- **Simulated dates.** One cell sets "today", so any week of the term can be replayed.

## Checking the agents

The [sample workbook](sample-data/TA_Operations_Workbook_SAMPLE.xlsx) has six planted problems. A small [rule-based script](evals/expected_results.py) works out the right answer without AI, and [its output](evals/expected-output.txt) is the answer key for the agents' emails.

```bash
pip install openpyxl
python evals/expected_results.py
```

The packet pictured above was generated from this answer key to show the format. It is an illustration, separate from the agents' own test emails.

## Known limitations

- Test mode and read-only access are enforced by the prompt. A production version should enforce both in code and connector permissions.
- Hours are self-reported. The flags surface oddities and leave the checking to a person.
- Suggested picks for unfilled tasks go by fewest sign-ups, with no rule for ties.
- Agent 1 has no out-of-term check, unlike the other two.

## What the pilot will measure

Professor minutes per week on coordination, share of TAs submitting hours on time, tasks still unfilled at their start date, and flags that led to a correction. Baseline first, then compare.

## Run it yourself

See [docs/setup.md](docs/setup.md).

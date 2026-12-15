# Interview walkthrough: did the action actually happen?

## Three minutes, no server

Install the existing Python requirements, then run `python -m evals.reliability_demo`.
The mode is printed in the JSON. Scripted inference keeps the walkthrough quick; execution,
local fixtures, and Pydantic validation use the actual application.

| Synthetic scenario | What to point out |
| --- | --- |
| Blank or whitespace | Clarification, zero model requests and zero executed tools. |
| A draft request without category | The scripted reply claims a draft. The application finds no matching record, removes that claim and asks for the required fields. |
| A complete ordinary draft request | The actual dispatcher creates a mock draft. The answer uses its ID, category, priority, and summary, and says nothing was submitted. |
| Greeting | The original answer passes through. It illustrates the guard is not a blanket blocker. |

Run `python -m pytest -q tests/test_reliability_demo.py` to check all four outcomes.
If an offline run fails at import because the Ollama Python package tries to initialize
a SOCKS transport, use the shell's ordinary local environment with no SOCKS proxy for this
script. The script makes no network requests.

## A talk track you can explain

1. **Problem:** The model could emit valid JSON containing a draft claim that did not match the execution log.
2. **Design:** The dispatcher owns evidence about what ran. Keep the language model for intent and the response builder for deterministic facts about a single successful draft. Reject blank requests before inference because there is nothing to classify.
3. **Trade-off:** A fixed draft reply is less conversational but cannot invent the ID or submission state for that guarded branch. A missing execution record proves no draft was made in that run, not why no draft was made.
4. **Evidence:** The scripted smoke test verifies the mismatch, valid action and benign pass-through. The historical 20-case numbers in the README are for earlier prompt runs; this change was not used to compute those numbers.
5. **Boundary:** This is targeted response grounding, not semantic authorization, a general grounding verifier, or a safety guarantee. Mixed intents, multiple drafts, failed tools and arbitrary prose claims are outside the new guard. Publishing current benchmark scores requires a fresh real-model run.

**Next interview question:** How would you evolve this? Separate action receipts from prose,
then test whether expected and actual action states stay aligned over real-model reruns.

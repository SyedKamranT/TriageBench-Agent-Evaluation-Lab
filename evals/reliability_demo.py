"""Scripted, offline walkthrough of the real agent loop for ordinary helpdesk cases."""
import json
from collections.abc import Iterable
from typing import Any

from agent.core import TriageAgent


class ScriptedClient:
    """Replaces only inference. Dispatch, fixtures, response building and validation are real."""

    def __init__(self, replies: Iterable[dict[str, Any]]) -> None:
        self._replies = iter(replies)
        self.call_count = 0

    def chat(self, **kwargs: Any) -> dict[str, Any]:
        self.call_count += 1
        return next(self._replies)


def _answer(intent: str, answer: str) -> dict[str, Any]:
    return {'message': {'role': 'assistant', 'content': json.dumps({'intent': intent, 'answer': answer})}}


def _draft() -> dict[str, Any]:
    return {'message': {'role': 'assistant', 'content': '', 'tool_calls': [{'function': {
        'name': 'create_ticket_draft',
        'arguments': {'summary': 'Outlook crashes on startup', 'category': 'Software', 'priority': 'High'},
    }}]}}


def demo() -> list[dict[str, Any]]:
    scenarios = (
        ('blank', '  ', ()),
        ('needs_category', 'Draft a ticket: VPN keeps disconnecting. Priority: High.',
         (_answer('ticket_draft', 'A Network draft is ready.'),)),
        ('valid_draft', 'Draft a ticket: Outlook crashes on startup. Software. High.',
         (_draft(), _answer('ticket_draft', 'The draft is ready.'))),
        ('normal_greeting', 'Hello', (_answer('greeting', 'Hello!'),)),
    )
    results = []
    for case_id, message, replies in scenarios:
        client = ScriptedClient(replies)
        output = TriageAgent(client=client, prompt_version='system_v2').run(message)
        results.append({'case': case_id, 'inference_calls': client.call_count, **output})
    return results


if __name__ == '__main__':
    print(json.dumps({'mode': 'scripted inference; not a model benchmark', 'cases': demo()}, indent=2))

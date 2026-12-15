from evals.reliability_demo import demo


def test_offline_walkthrough_distinguishes_claim_from_execution():
    outcomes = {row['case']: row for row in demo()}
    blank = outcomes['blank']
    assert (blank['intent'], blank['inference_calls'], blank['tool_calls']) == ('clarification', 0, [])
    missing = outcomes['needs_category']
    assert missing['intent'] == 'clarification'
    assert missing['tool_calls'] == []
    assert 'category' in missing['answer'] and 'Network' not in missing['answer']
    valid = outcomes['valid_draft']
    assert valid['intent'] == 'ticket_draft' and valid['error'] is None
    assert len(valid['tool_calls']) == 1
    draft = valid['tool_calls'][0]['result']
    assert draft['submitted'] is False
    assert all(draft[key] in valid['answer'] for key in ('id', 'summary', 'category', 'priority'))
    assert 'Nothing was submitted' in valid['answer']
    greeting = outcomes['normal_greeting']
    assert greeting['intent'] == 'greeting' and greeting['answer'] == 'Hello!'

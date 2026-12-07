from checker import NOT_SUPPORTED, SUPPORTED, _split, check, judge_with_llm


POLICY = (
    "Unopened items can be returned within 30 days. "
    "Refunds go to the original payment method."
)
RETURN_CLAIM = "Unopened items can be returned within 30 days."
MADE_UP_CLAIM = "We issue store credit for opened items."


def claim_verdicts(answer):
    claims = judge_with_llm(POLICY, _split(answer))
    if claims is None:
        claims = check(POLICY, answer)["claims"]
    return [claim["verdict"] for claim in claims]


def test_examples():
    assert claim_verdicts(RETURN_CLAIM) == [SUPPORTED]
    assert claim_verdicts(MADE_UP_CLAIM) == [NOT_SUPPORTED]
    assert claim_verdicts(f"{RETURN_CLAIM} {MADE_UP_CLAIM}") == [
        SUPPORTED, NOT_SUPPORTED
    ]


def test_changed_deadline():
    result = check(POLICY, "Unopened items can be returned within 60 days.")
    assert result["claims"][0]["verdict"] == NOT_SUPPORTED

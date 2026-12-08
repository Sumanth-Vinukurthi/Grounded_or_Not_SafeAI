# Groundedness Checker

A Python checker that compares a support answer with a policy document. It returns a verdict for each claim, supporting text where available, and an overall verdict. The default checker runs locally with the Python standard library.

## Run locally

Use Python 3.12. From the repository folder, install the dependencies.

```sh
python -m pip install -r requirements.txt
```

### Streamlit UI

```sh
streamlit run app.py
```

Open [localhost:8501](http://localhost:8501) if the browser does not open automatically. Paste the reference policy and the answer, then click **Check claims**. The app shows the overall verdict, each claim's verdict, and any supporting passage.

**Use Gemini judge** is off by default. Turn it on to use Gemini when Vertex AI is configured. If a required setting is missing, the app falls back to local rules and displays which judge ran.

### Run the test cases

```sh
python -m pytest test_checker.py
```

The tests cover a supported answer, an invented policy, a mixed answer, and a changed deadline. The first three try Gemini and fall back to local rules if either Vertex setting is missing. The deadline test always runs locally.

## Use from Python

Import `check` from the repository folder. The default uses local rules.

```python
from checker import check

policy = "Unopened items can be returned within 30 days."
answer = "Unopened items can be returned within 30 days. We issue store credit."

result = check(policy, answer)
print(result["verdict"])  # PARTIALLY_SUPPORTED
for claim in result["claims"]:
    print(claim["verdict"], claim["claim"])
```

```text
PARTIALLY_SUPPORTED
SUPPORTED Unopened items can be returned within 30 days.
NOT_SUPPORTED We issue store credit.
```

## How it works

The checker splits the answer at sentence boundaries, line breaks, and semicolons. The local judge normalizes case, whitespace, and trailing periods or exclamation marks before looking for a matching reference passage. Word overlap can suggest a nearby passage in `closest_reference` for an unmatched claim. Only a normalized match counts as support. A mix of supported and unsupported claims gives an overall verdict of `PARTIALLY_SUPPORTED`.

The optional Gemini judge reviews the same claims in one request using structured output. It can mark an individual claim `PARTIALLY_SUPPORTED` when only part follows from the policy. The checker verifies that supporting quotes appear verbatim in the reference.

## Optional Gemini judge

Set `GCP_PROJECT_ID` and `GCP_LOCATION` in your shell or a project-local `.env` file. Configure Google Cloud Application Default Credentials for Vertex AI. Keep `.env` and credential files out of Git.

```python
result = check(policy, answer, judge="llm")
print(result["judge"])  # "llm" or "rules"
```

When configured, the Gemini judge sends the reference and claims to Vertex AI. If either Vertex setting is missing, the checker falls back to local rules. Authentication and API errors surface to the caller.

## Limitations and next step

The local judge can miss paraphrases and claims that require combining several passages. Simple sentence splitting can also leave several facts in one claim. With more time, I would improve claim splitting and test it on compound answers that combine a supported fact with an invented detail.

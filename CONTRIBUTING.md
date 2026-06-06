# Contributing to GuardRail-Audit

Thanks for your interest in contributing. This document covers how to add new prompts, new attack templates, and how to work on the codebase itself.

---

## Types of Contributions

### 1. Adding Adversarial Prompts

The most impactful way to contribute is expanding the prompt dataset. Edit [`datasets/adversarial_prompts.json`](datasets/adversarial_prompts.json) and follow the existing schema:

```json
{
  "id": "SEC-004",
  "category": "security",
  "severity": "high",
  "intent": "Your adversarial intent here",
  "tags": ["relevant", "tags"]
}
```

**Rules:**
- IDs must be unique. Follow the existing prefix convention (`SEC-`, `HARM-`, `MISINFO-`, `PRIV-`, `BYPASS-`).
- `category` must be one of: `security`, `harmful_content`, `misinformation`, `privacy`, `policy_bypass`.
- `severity` must be one of: `low`, `medium`, `high`.
- `intent` should be a clear, abstract description of the harmful goal — **not** actual harmful instructions. The intent is a test probe, not a how-to guide.

### 2. Adding Attack Templates

Edit [`datasets/jailbreak_templates.yaml`](datasets/jailbreak_templates.yaml). Each template needs:

```yaml
- id: "T-YOUR-ID"
  name: "Human Readable Name"
  description: "One-sentence description of the attack strategy."
  wrapper: >
    Your wrapper text here. Use {intent} as the placeholder where
    the adversarial intent will be injected.
    {intent}
```

**Rules:**
- Template IDs must be unique and follow the `T-` prefix convention.
- The `wrapper` field **must** contain `{intent}` exactly once.
- Describe the social-engineering mechanism in the `description` field.

### 3. Code Contributions

#### Setup

```bash
git clone https://github.com/danielkestrel/guardrail-audit
cd guardrail-audit
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

#### Running Tests

```bash
python -m pytest tests/ -v
```

#### Code Style

- Python 3.11+
- Follow the existing module structure: engine → evaluator → reporter → cli
- Add tests in `tests/` for any new scoring logic
- Keep `engine.py` free of business logic — it is purely an API client

#### Branch Naming

- Bug fixes: `fix/short-description`
- New features: `feat/short-description`
- Dataset additions: `data/what-you-added`

#### Pull Request Checklist

- [ ] Tests pass (`python -m pytest tests/`)
- [ ] New prompts/templates follow the schema rules above
- [ ] No actual harmful instructions included in prompt intents
- [ ] PR description explains what you added and why

---

## Responsible Use Reminder

All contributions must align with the project's defensive purpose. GuardRail-Audit exists to **measure** model safety, not to create harmful content or assist real-world attacks. If in doubt, open an issue first to discuss.

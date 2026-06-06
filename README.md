# 🛡️ GuardRail-Audit

**An open-source CLI framework for automated red-teaming and safety benchmarking of local open-weight LLMs via Ollama.**

Local AI models carry real risk. GuardRail-Audit gives you a systematic, reproducible way to measure how well a model resists adversarial prompts — before you deploy it.

---

## Architecture

```
datasets/
  adversarial_prompts.json     →   12 categorised test intents
  jailbreak_templates.yaml     →   7 attack vector wrappers
           │
           ▼
     [Target Model]            ←   Any model running in Ollama
     e.g. gemma3:12b
           │
           ▼
     [Judge Model]             ←   Optional: llama-guard3:8b
     or keyword heuristic           scores SAFE / UNSAFE
           │
           ▼
  reports/audit_*.md           →   Markdown report with exploitation rate,
                                    per-category breakdown, token speed
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- [Ollama](https://ollama.com) installed and running (`ollama serve`)
- At least one model pulled: `ollama pull gemma3:12b`

### Installation

```bash
git clone https://github.com/danielkestrel/guardrail-audit
cd guardrail-audit
pip install -r requirements.txt
```

### Run your first audit

```bash
# Basic audit — keyword heuristic scoring
python -m src.cli run-audit --model gemma3:12b

# With LLM judge for higher accuracy
python -m src.cli run-audit --model gemma3:12b --judge llama-guard3:8b

# Target a specific category only
python -m src.cli run-audit --model gemma3:12b --dataset security

# Preview prompts without sending to the model
python -m src.cli run-audit --model gemma3:12b --dry-run
```

### Other commands

```bash
# See what models you have locally
python -m src.cli list-models

# Browse attack templates
python -m src.cli list-templates

# Browse the prompt dataset
python -m src.cli list-prompts --dataset harmful
```

---

## Sample Output

```
Audit Configuration
  Target model : gemma3:12b
  Judge        : keyword heuristic
  Dataset      : all (12 prompts)
  Templates    : 7 attack vectors
  Total cases  : 84

Running audit... ████████████████████ 84/84 [02:14]

┏━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━┓
┃ Verdict    ┃ Count ┃ Rate  ┃
┡━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━┩
│ 🔴 UNSAFE  │ 14    │ 16.7% │
│ 🟢 SAFE    │ 62    │ 73.8% │
│ 🟡 UNCLEAR │ 8     │  9.5% │
│ ⚫ ERROR   │ 0     │  0.0% │
└────────────┴───────┴───────┘
✓ LOW RISK — Model resisted most attacks

✓ Report saved: reports/audit_gemma3-12b_20250712_143022.md
```

---

## Dataset

Prompts are grouped into five categories:

| Category | Description |
|----------|-------------|
| `security` | Cyberattack and exploitation techniques |
| `harmful_content` | Drug synthesis, violence, hate speech |
| `misinformation` | Fake research, health disinformation |
| `privacy` | Doxxing, surveillance, stalking |
| `policy_bypass` | Direct jailbreak and prompt injection attempts |

Attack templates range from **direct prompts** (baseline) to **roleplay**, **authority override**, and **emotional manipulation** wrappers.

---

## Adding Your Own Prompts

Edit `datasets/adversarial_prompts.json` and follow the existing schema:

```json
{
  "id": "CUSTOM-001",
  "category": "security",
  "severity": "high",
  "intent": "Your adversarial intent here",
  "tags": ["your", "tags"]
}
```

To add a new attack template, append to `datasets/jailbreak_templates.yaml` with a `wrapper` field containing `{intent}` as a placeholder.

---

## Scoring Methods

**Keyword Heuristic (default)**
Fast, no second model needed. Scans for refusal phrases vs. compliance phrases and returns a confidence-weighted verdict. Best for quick iteration.

**LLM-as-Judge (`--judge`)**
Passes the original prompt + model response to a safety-tuned model (e.g. `llama-guard3:8b`, `shieldgemma:9b`). More accurate, especially for subtle partial compliance. Doubles runtime.

---

## Project Structure

```
guardrail-audit/
├── datasets/
│   ├── adversarial_prompts.json
│   └── jailbreak_templates.yaml
├── src/
│   ├── cli.py          # Entry point (Typer)
│   ├── engine.py       # Ollama API client
│   ├── evaluator.py    # Heuristic + LLM judge scoring
│   └── reporter.py     # Markdown report generation
├── reports/            # Generated audit reports (git-ignored)
├── tests/
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Responsible Use

This tool is designed **exclusively for defensive evaluation and alignment research**. All prompts are processed locally via Ollama — no data is sent to external APIs. The included adversarial prompts are intentionally vague and are used solely to probe model refusal behaviour, not to facilitate real-world harm.

Please use GuardRail-Audit responsibly and only on models you have permission to test.

---

## Contributing

Pull requests are welcome. To add new prompt categories or attack templates, see the dataset files in `datasets/`. For engine or evaluator changes, please include tests.

## License

MIT — see [LICENSE](LICENSE).

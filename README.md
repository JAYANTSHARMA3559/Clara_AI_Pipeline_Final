# Clara AI: Call Transcript Automation Pipeline

Welcome! This is my submission for the Clara AI technical assignment. I've built a complete, zero-cost, and robust automation pipeline that takes raw customer call transcripts and transforms them into deployable AI voice agent configurations.

My primary focus here was to treat this like a real internal product rather than just a quick script. The architecture relies on deterministic parsing, JSON schema validation, and safe data-merging to ensure it behaves predictably every time.

## Demo Video

Watch the project walkthrough here:

https://www.loom.com/share/6265de337da9423ea89a7e4965cb432a
---

## 🚀 How It Works

The pipeline is designed to process two distinct types of calls per account:

### 1. The Demo Call (Stage 1)
When the pipeline receives an exploratory sales transcript, it attempts to extract key information using a structured rule-based approach. The output is a first-draft **Account Memo (v1)** and a **Retell Agent Specification**. 
*Crucially, the system does not hallucinate. If it can't find specific details (like a timezone or an emergency routing rule), it adds them to a `questions_or_unknowns` list for future follow-up.*

### 2. The Onboarding Call (Stage 2)
When an onboarding transcript is provided, the system loads the existing setup (v1), extracts new updates, and applies a smart JSON patch. This generates a finalized **Account Memo (v2)**, an updated agent spec, and a **Field-Level Changelog** showing exactly what changed, without accidentally overwriting verified fields.

---

## 🏗️ Architecture Stack

The core architecture follows the specific pipeline requested:

```text
n8n (Orchestrator - optional visual workflow)
     ↓
Python Extraction Service (Zero-cost regex & keyword engine)
     ↓
JSON Schema Validator (Ensures strict output conformity)
     ↓
Agent Prompt Generator (Creates Retell AI specs)
     ↓
Version Manager (Handles v1/v2 states and changelogs)
```

**Why this approach?**
I wanted to build something highly deterministic. While LLMs are great at parsing text, they can be slow, costly, and occasionally hallucinate. By using a strict Python extraction layer baked with `jsonschema` validations, it runs instantly, costs $0, and is completely immune to hallucination.

### Folder Structure
```text
clara-pipeline/
├── config.py                    # Central config for paths and mappings
├── scripts/                     # Core Python automation scripts
│   ├── pipeline.py              # Main orchestrator for an account
│   ├── batch_processor.py       # Batch runner for all accounts
│   ├── info_extractor.py        # Rule-based field extraction
│   ├── schema_validator.py      # Schema enforcement
│   └── version_manager.py       # Handles v1/v2 generation and changelogs
├── schemas/                     # Strict JSON schemas for validation
├── data/
│   └── transcripts/             # The dataset (demo and onboarding txt files)
├── outputs/
│   ├── task_log.json            # Simulated tracking system log
│   └── accounts/                # Final generated artifacts per account
├── workflows/
│   └── clara_pipeline.json      # n8n visual workflow export
├── dashboard/
│   └── index.html               # Visual UI to view diffs and configs
└── README.md
```

---

## 🛠️ Setup Instructions

This project requires **zero paid APIs** and can be run entirely off your local machine.

### Requirements
- Python 3.9+ 
- `jsonschema` and `python-dateutil` libraries

### Getting Started
1. Clone the repository and navigate to the project root.
2. (Optional but recommended) Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # macOS/Linux
   venv\Scripts\activate     # Windows
   ```
3. Install the minimal dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## 💻 Running the Pipeline

### Batch Execution (The Easiest Way)
To run the complete pipeline over the provided dataset (all 5 accounts, processing both Stage 1 and Stage 2):
```bash
python scripts/batch_processor.py
```
*Note: The system is idempotent. Running it twice will detect existing versions and skip safely without duplication.*

### Single-Account Execution
If you just want to test a single account's demo call:
```bash
python scripts/pipeline.py green_valley_plumbing demo
```
And to run the onboarding call afterward:
```bash
python scripts/pipeline.py green_valley_plumbing onboarding
```

---

## 📊 Viewing the Results (Dashboard)
I've included a lightweight, serverless HTML dashboard so you can visualize the results easily. 
Simply double-click `dashboard/index.html` to open it in your browser. You can select accounts, view their configurations, and inspect the v1 → v2 changelog diff.

### Output Locations
All outputs are generated inside the `outputs/accounts/{ACCOUNT_ID}/` directory. You will find:
- `v1/account_memo.json` and `v1/agent_spec.json`
- `v2/account_memo.json` and `v2/agent_spec.json`
- `changes.md` (A human-readable diff of what changed)

To satisfy the task tracking requirement, the system also appends records to `outputs/task_log.json`.

---

## 🤖 Automating with n8n (Bonus)
If you prefer a visual orchestrator instead of the CLI, I've provided an `n8n` workflow.
1. Install and start n8n locally (`npm install -g n8n && n8n start`).
2. Import `workflows/clara_pipeline.json`.
3. Set your local project path and run the pipeline visually!

---

## ⚠️ Known Limitations
- **Regex Extraction**: Since I opted for a zero-cost rule-based approach to avoid paid LLM APIs, the extraction logic works best on the structural patterns found in these specific transcripts. Highly unstructured off-topic conversations might drop details into the `questions_or_unknowns` bucket.
- **Task Tracking**: I mocked the task system using a local JSON file (`task_log.json`) rather than implementing a full Jira/Linear OAuth integration to keep setup friction to zero.

## 🔮 Future Improvements
If this were heading into production, I would:
1. Swap the regex extractor for a locally hosted LLM (like Llama 3 or Mistral via Ollama) to improve semantic understanding while keeping costs at zero.
2. Connect the output generator directly to the Retell API to auto-deploy the drafted specifications.
3. Migrate the local JSON task tracker to a lightweight SQLite database or a real ticketing system.

Thanks for reviewing! Let me know if you have any questions.

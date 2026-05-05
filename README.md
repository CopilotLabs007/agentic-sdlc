# Agentic-SDLC

A lightweight VS Code custom-agent workspace for demonstrating an Agentic SDLC flow.

## Default Implementation Stack

- Python 3.11+
- Flask
- SQLite (local MVP)
- pytest

## Repository Structure

- `.github/agents/plan.agent.md` - Planning agent (BRD, Epics, Features)
- `.github/agents/hld.agent.md` - HLD and data model agent
- `.github/agents/arch.agent.md` - Architecture and Mermaid diagrams agent
- `.github/agents/design.agent.md` - UI/UX wireframe agent
- `.github/agents/dev.agent.md` - Development/implementation agent

## Quick Start

1. Open this folder in VS Code.
2. Ensure GitHub Copilot custom agents are enabled.
3. Start with the Plan agent and provide a simple business requirement.
4. Run agents in order:
   - Plan -> HLD -> Architecture -> Design -> Dev
5. Store generated documentation under `docs/` and wireframes under `wireframes/`.

## Dev Bootstrap (Python + Flask)

1. Create and activate a virtual environment.
2. Install dependencies from `requirements.txt`.
3. Start Flask app.
4. Run tests.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app src.app run --debug
pytest -q
```

## Suggested Demo Prompt

"Plan an MVP appointment booking app where users can search doctors, book a slot, and manage bookings."

Then pass outputs stage by stage to the next agent.

## Quick Demo – Task Management App

A fully worked, self-consistent example showing how a real business idea flows through all 5 SDLC agent stages. Use it to understand the pipeline, onboard new teams, or run a live demonstration.

### Demo Artefacts

| Stage | Agent | Output Files |
|-------|-------|-------------|
| 1 · Plan | `plan` | [`demo/docs/BRD.md`](demo/docs/BRD.md), [`demo/docs/Epics.md`](demo/docs/Epics.md), [`demo/docs/Features.md`](demo/docs/Features.md) |
| 2 · HLD | `hld` | [`demo/docs/TaskApp_HLD.md`](demo/docs/TaskApp_HLD.md), [`demo/docs/TaskApp_DataModel.md`](demo/docs/TaskApp_DataModel.md) |
| 3 · Architecture | `arch` | [`demo/docs/TaskApp_Architecture.md`](demo/docs/TaskApp_Architecture.md) |
| 4 · Design | `design` | [`demo/wireframes/`](demo/wireframes/) |
| 5 · Dev | `dev` | [`demo/src/`](demo/src/), [`demo/tests/`](demo/tests/), [`demo/requirements.txt`](demo/requirements.txt), [`demo/docs/ImplementationNotes.md`](demo/docs/ImplementationNotes.md) |

### Step-by-Step Instructions

#### Prerequisites

- Python 3.11+
- VS Code with GitHub Copilot custom agents enabled

#### Step 1 – Review the Plan artefacts

Open [`demo/docs/BRD.md`](demo/docs/BRD.md) to see the Business Requirements Document for the **Task Management App** MVP. Explore `Epics.md` and `Features.md` to see how a business idea is broken into epics and user stories.

> **To regenerate with the plan agent:**
> ```
> Create BRD, Epics, and Features for this MVP:
> Build a Task Management App where users can create, assign, and track tasks to completion.
> Keep scope MVP-only and include measurable success criteria.
> ```

#### Step 2 – Review the HLD and Data Model

Open [`demo/docs/TaskApp_HLD.md`](demo/docs/TaskApp_HLD.md) for the layered architecture overview and [`demo/docs/TaskApp_DataModel.md`](demo/docs/TaskApp_DataModel.md) for the ERD and entity definitions.

> **To regenerate with the hld agent:**
> ```
> Use the generated docs artifacts and produce TaskApp_HLD and TaskApp_DataModel for MVP only.
> ```

#### Step 3 – Review the Architecture

Open [`demo/docs/TaskApp_Architecture.md`](demo/docs/TaskApp_Architecture.md) to see all required Mermaid diagrams (System Context, Component, Deployment, Data Flow, Sequence) with full NFR analysis.

> **To regenerate with the arch agent:**
> ```
> Create docs/TaskApp_Architecture.md from HLD and planning docs.
> Include Mermaid diagrams and NFR mapping for MVP.
> Required diagrams: System context, Component, Deployment, Data flow, and key Sequence diagrams.
> ```

#### Step 4 – Review the Wireframes

Browse [`demo/wireframes/`](demo/wireframes/) for Markdown wireframes covering login, register, dashboard, task form, and task detail screens.

> **To regenerate with the design agent:**
> ```
> Generate MVP wireframes for the task management flow based on BRD and HLD.
> Cover: login, register, dashboard with filters, task create/edit form, task detail.
> ```

#### Step 5 – Run the Flask App

```bash
cd demo
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Initialise the database
python -c "
from src.app import create_app
from src.extensions import db
app = create_app()
with app.app_context():
    db.create_all()
"

# Start the app
SECRET_KEY=demo-secret flask --app src.app run --debug
```

Open **http://localhost:5000**, register an account, and start creating tasks.

#### Step 6 – Run the Tests

```bash
# From the repository root:
pip install -r demo/requirements.txt
pytest demo/tests -v
```

Expected: **40 tests passing**.

> **To regenerate with the dev agent:**
> ```
> Implement the MVP strictly from approved artifacts and wireframes using Python 3.11+, Flask, SQLite, and pytest.
> Deliver src/, tests/, requirements.txt, and docs/ImplementationNotes.md.
> ```

### Demo Validation Checklist

- [ ] All 5 stage outputs are present under `demo/`
- [ ] BRD objectives trace through to implemented features
- [ ] Architecture diagrams render in Markdown preview
- [ ] Wireframes cover the complete task lifecycle
- [ ] `flask run` starts the app on port 5000
- [ ] `pytest demo/tests -v` passes with 40 tests

## Notes

If files do not appear in Explorer, run **Developer: Reload Window** in VS Code.

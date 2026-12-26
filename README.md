# Multi-Agent Workflow Simulator

The name refers to a local orchestration exercise: planner, worker and reviewer roles have distinct responsibilities, but they are deterministic Python functions rather than external AI agents.

[![Tests](https://github.com/Ykpern/multi-agent-workflow/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/multi-agent-workflow/actions/workflows/tests.yml)

## Start with a reproducible request

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/multi-agent-workflow.git
cd multi-agent-workflow
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Task identity before stage scheduling

The core workflow sends each text task through named roles and reports acceptance, duplicates and stage activity. The independent graph normalizes task text, groups duplicate requests, rejects blank tasks and records the stage dependency sequence for canonical work.

Normalize text before grouping repeated work. The graph records deterministic stage dependencies and canonical IDs; these named roles do not call external autonomous agents.

### Canonical task graph

Planner, worker and reviewer are local deterministic stages. Only distinct nonempty normalized tasks get a new three-stage dependency record.

```mermaid
flowchart TD
    START["Initialize canonical task registry"] --> A
    A["Task ID and text"] --> B["Normalize case and whitespace"]
    B --> C{"Text empty?"}
    C -->|Yes| D["Record rejected"]
    C -->|No| E{"Canonical text already seen?"}
    E -->|Yes| F["Record duplicate and link original ID"]
    E -->|No| G["Register canonical task"]
    G --> H["Plan stage"]
    H --> I["Execute stage depends on plan"]
    I --> J["Review stage depends on execute"]
    J --> K["Record task graph as ready"]
    D --> L{"More tasks?"}
    F --> L
    K --> L
    L -->|Yes| A
    L -->|No| M["Canonical tasks and duplicate groups"]
```

## Process each canonical task once

Two text tasks differ only in casing and whitespace, a third is blank and a fourth requests review. The sample ends with two completions, one duplicate and one rejection; the canonical task graph groups `b` under `a`.

`tasks` includes an ID and text; whitespace normalization and duplicate detection are demonstrated in the sample.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `tasks`: array (4 items; object).

- Core outcome totals: `{"complete": 2, "duplicate": 1, "rejected": 1}` (`status_counts`)
- Distinct normalized tasks: `2` (`engineering_analysis.canonical_tasks`)
- Canonical task to duplicate IDs mapping: `{"a": ["b"]}` (`engineering_analysis.duplicate_groups`)

## Local service and batch requests

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

## Regression and integration checks

[`test_execution_graph.py`](test_execution_graph.py) checks the sample invariants, including:

```python
self.assertEqual(report['canonical_tasks'], 2)
self.assertEqual(report['duplicate_groups']['a'], ['b'])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_agent_roles.py
python test_task_orchestration.py
python test_server.py
python test_execution_graph.py
python test_client.py
python test_batch_runner.py
```

## Implementation entry points

- [`agent_roles.py`](agent_roles.py) — Run deterministic role stages. Code: `planner`, `worker`, `reviewer`, `run`.
- [`task_orchestration.py`](task_orchestration.py) — Workflow state report (scenario orchestration). Code: `base_run`, `run`.
- [`execution_graph.py`](execution_graph.py) — Build canonical task graph. Code: `analyze`.

## Exercise another request sequence

Submit two differently formatted versions of the same text and one new task; inspect deduplication and dependencies.

## Deployment boundaries

No external agent models, asynchronous worker cluster or production execution environment are used.

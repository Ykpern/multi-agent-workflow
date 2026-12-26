# Multi-Agent Workflow Simulator

[![Tests](https://github.com/Ykpern/multi-agent-workflow/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/multi-agent-workflow/actions/workflows/tests.yml)

The name refers to a local orchestration exercise: planner, worker and reviewer roles have distinct responsibilities, but they are deterministic Python functions rather than external AI agents.

## How it works

The core workflow sends each text task through named roles and reports acceptance, duplicates and stage activity. The independent graph normalizes task text, groups duplicate requests, rejects blank tasks and records the stage dependency sequence for canonical work.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/multi-agent-workflow.git
cd multi-agent-workflow
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`tasks` includes an ID and text; whitespace normalization and duplicate detection are demonstrated in the sample.

| Field | Shape in the fixture |
| --- | --- |
| `tasks` | array (4 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "tasks": [
    {
      "id": "a",
      "text": "Plan work"
    },
    {
      "id": "b",
      "text": " plan   work "
    },
    {
      "id": "c",
      "text": ""
    },
    {
      "id": "d",
      "text": "Review code"
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `status_counts` | Core outcome totals | `{"complete": 2, "duplicate": 1, "rejected": 1}` |
| `engineering_analysis.canonical_tasks` | Distinct normalized tasks | `2` |
| `engineering_analysis.duplicate_groups` | Canonical task to duplicate IDs mapping | `{"a": ["b"]}` |

The `engineering_analysis` section comes from `execution_graph.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Submit two differently formatted versions of the same text and one new task; inspect deduplication and dependencies.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`agent_roles.py`](agent_roles.py) | Run deterministic role stages. |
| [`task_orchestration.py`](task_orchestration.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`execution_graph.py`](execution_graph.py) | Build canonical task graph. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `execution_graph.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_execution_graph.py`](test_execution_graph.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['canonical_tasks'], 2)
self.assertEqual(report['duplicate_groups']['a'], ['b'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_agent_roles.py
python test_task_orchestration.py
python test_server.py
python test_execution_graph.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No external agent models, asynchronous worker cluster or production execution environment are used.

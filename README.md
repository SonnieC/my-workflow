# MyWorkflow

Durable-execution workflows on [Temporal](https://temporal.io), with a worker that
auto-discovers every workflow in the `workflows` package (subpackages included), so a new
file needs no other registration.

## Layout

- `apps/worker/src/worker/entrypoints/worker.py` — worker entrypoint; scans the `workflows`
  package and registers every `@workflow.defn` class and `@activity.defn` function it finds.
- `apps/worker/src/workflows/` — workflow and activity code.
- `apps/worker/src/workflows/hello_world.py` — the `hello-world` workflow: takes a `name`,
  runs a single `greet` activity.

## Setup

```bash
uv sync
```

## Run

Start a dev server, then the worker:

```bash
uv run temporal server start-dev
uv run myworkflow-worker
```

Start the workflow from another terminal (or the Temporal UI at http://localhost:8233):

```bash
uv run temporal workflow start --task-queue myworkflow --type hello-world --input '"World"'
```

## Tests

```bash
uv run pytest
```

## Durability

Workflow steps are activities, so if the worker stops mid-execution the platform resumes
from the last completed activity instead of starting over.

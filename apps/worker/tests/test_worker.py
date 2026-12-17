from temporalio.client import Client
from temporalio.testing import ActivityEnvironment, WorkflowEnvironment
from temporalio.worker import Worker

from worker.entrypoints.worker import TASK_QUEUE, discover_activities, discover_workflows
from workflows.activities.greet import greet


async def test_greet_activity_returns_greeting():
    result = await ActivityEnvironment().run(greet, "Ada")
    assert result == "Hello, Ada!"


def test_discovery_finds_hello_world():
    names = {w.__temporal_workflow_definition.name for w in discover_workflows()}
    assert "hello-world" in names


def test_discovery_finds_greet_activity():
    assert greet in discover_activities()


async def test_hello_world_workflow_end_to_end():
    async with await WorkflowEnvironment.start_time_skipping() as env:
        client: Client = env.client
        async with Worker(
            client,
            task_queue=TASK_QUEUE,
            workflows=discover_workflows(),
            activities=discover_activities(),
        ):
            result = await client.execute_workflow(
                "hello-world",
                "Ada",
                id="hello-world-test",
                task_queue=TASK_QUEUE,
            )
    assert result == "Hello, Ada!"

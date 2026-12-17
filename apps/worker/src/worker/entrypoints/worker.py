import asyncio
import importlib
import inspect
import logging
import pkgutil

import workflows
from temporalio.client import Client
from temporalio.worker import Worker

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

TASK_QUEUE = "myworkflow"
TEMPORAL_ADDRESS = "localhost:7233"


def _workflow_modules():
    for module_info in pkgutil.walk_packages(
        workflows.__path__, prefix=f"{workflows.__name__}."
    ):
        yield importlib.import_module(module_info.name)


def discover_workflows() -> list:
    classes = {}
    for module in _workflow_modules():
        for obj in vars(module).values():
            if inspect.isclass(obj) and hasattr(obj, "__temporal_workflow_definition"):
                classes[id(obj)] = obj
    return list(classes.values())


def discover_activities() -> list:
    functions = {}
    for module in _workflow_modules():
        for obj in vars(module).values():
            if callable(obj) and hasattr(obj, "__temporal_activity_definition"):
                functions[id(obj)] = obj
    return list(functions.values())


async def run_worker() -> None:
    client = await Client.connect(TEMPORAL_ADDRESS)
    workflow_classes = discover_workflows()
    activities = discover_activities()
    logger.info(
        "Discovered workflows: %s",
        sorted(d.__temporal_workflow_definition.name for d in workflow_classes),
    )
    logger.info("Discovered activities: %s", sorted(a.__name__ for a in activities))
    async with Worker(
        client,
        task_queue=TASK_QUEUE,
        workflows=workflow_classes,
        activities=activities,
    ):
        logger.info("Worker started on task queue %r", TASK_QUEUE)
        await asyncio.Event().wait()


def main() -> None:
    asyncio.run(run_worker())

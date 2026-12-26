import logging
import time
from functools import wraps


logger = logging.getLogger("ai_dev_assistant.performance")


def timed_node(node_name, node_function):
    """
    Measure LangGraph node execution time.

    Preserves:
    - Original node inputs
    - Original node outputs
    - Exception propagation
    - LangGraph compatibility
    """

    @wraps(node_function)
    def wrapper(state, *args, **kwargs):

        start_time = time.perf_counter()

        logger.info(
            "[START] %s",
            node_name
        )

        try:

            result = node_function(
                state,
                *args,
                **kwargs
            )

            duration = (
                time.perf_counter() - start_time
            )

            logger.info(
                "[SUCCESS] %s completed in %.2f seconds",
                node_name,
                duration
            )

            return result

        except Exception:

            duration = (
                time.perf_counter() - start_time
            )

            logger.exception(
                "[FAILED] %s after %.2f seconds",
                node_name,
                duration
            )

            raise

    return wrapper
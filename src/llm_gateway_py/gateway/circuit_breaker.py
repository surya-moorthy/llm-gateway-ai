import time
import inspect
import logging

from pydantic import BaseModel

from enum import Enum


class State(str, Enum):
    OPEN = "open"
    CLOSED = "closed"
    HALF_OPEN = "half_open"

class CircuitBreaker:
    def __init__(self, failure_threshold = 5, recovery_timeout = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.no_of_failures = 0
        self.last_failure = None
        self.state = State.CLOSED

    async def call(self, func, *args, **kwargs):
        if self.state == State.OPEN:
            if time.time() - self.last_failure > self.recovery_timeout:
                self.state = State.HALF_OPEN
                logging.info("Circuit breaker transitioning to HALF_OPEN")
            else:
                logging.warning("Circuit breaker is OPEN — skipping request")
                raise Exception("Circuit Breaker is OPEN")

        try:
            result = func(*args, **kwargs)

            if inspect.isawaitable(result):
                result = await result

            self._on_success()
            return result
        except:
            self._on_failure()
            raise

    def _on_success(self):
        self.state = State.CLOSED
        self.no_of_failures = 0

    def _on_failure(self):
        self.no_of_failures += 1
        self.last_failure = time.time()

        logging.warning(
            "Circuit breaker failure %d/%d",
            self.no_of_failures,
            self.failure_threshold,
        )

        if self.no_of_failures >= self.failure_threshold:
            self.state = State.OPEN

            logging.warning(
                "Circuit breaker OPEN for %s seconds",
                self.recovery_timeout,
            )
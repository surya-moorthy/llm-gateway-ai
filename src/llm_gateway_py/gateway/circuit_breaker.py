import time
import inspect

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
            else:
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
        if self.no_of_failures >= self.failure_threshold:
            self.state = State.OPEN
class CircuitBreaker:
    def __init__(self, timeout, threshold):
        self.timeout = timeout
        self.threshold = threshold
        self.state = "closed"
        self.failure_count = 0
        self.opened_at = None

    def is_closed(self):
        return self.state == "closed"

    def is_open(self):
        return self.state == "open"

    def is_half_open(self):
        return self.state == "half-open"

    def reset(self):
        self.state = "closed"
        self.failure_count = 0
        self.opened_at = None

    def try_execute(self, func):
        if self.is_open():
            if self_opened_at := self.opened_at:
                if (datetime.now() - self_opened_at).total_seconds() > self.timeout:
                    self.state = "half-open"
            else:
                return False

        if self.is_half_open():
            try:
                result = func()
                self.reset()
                return result
            except Exception:
                self.state = "open"
                self.opened_at = datetime.now()
                self.failure_count += 1
                if self.failure_count >= self.threshold:
                    return False

        if self.is_closed():
            try:
                result = func()
                return result
            except Exception:
                self.failure_count += 1
                if self.failure_count >= self.threshold:
                    self.state = "open"
                    self.opened_at = datetime.now()
                return False

import datetime
import time

def example_function():
    import random
    if random.random() > 0.5:
        raise Exception("Example exception")
    return "Success"

cb = CircuitBreaker(timeout=5, threshold=3)

for _ in range(10):
    result = cb.try_execute(example_function)
    print(f"Result: {result}")
    print(f"State: {cb.state}")
    time.sleep(1)
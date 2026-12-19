from collections import deque
import time


class RateLimiter:

    def __init__(self, max_calls, time_window):
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls = deque()

    def allow_request(self):
        now = time.monotonic()

        # Xóa các request đã nằm ngoài time window
        while self.calls and now - self.calls[0] >= self.time_window:
            self.calls.popleft()

        if len(self.calls) >= self.max_calls:
            return False

        self.calls.append(now)
        return True
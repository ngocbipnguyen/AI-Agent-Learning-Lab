from collections import defaultdict, deque
import time


class RateLimiter:

    def __init__(self, max_calls, time_window):
        self.max_calls = max_calls
        self.time_window = time_window

        # Lưu lịch sử request riêng cho từng user
        self.calls = defaultdict(deque)

    def allow_request(self, user_id: str):
        now = time.monotonic()

        user_calls = self.calls[user_id]

        # Xóa request đã hết time window
        while user_calls and now - user_calls[0] >= self.time_window:
            user_calls.popleft()

        if len(user_calls) >= self.max_calls:
            return False

        user_calls.append(now)
        return True
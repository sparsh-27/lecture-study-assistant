import datetime as dt


class DailyLimiter:
    """In memory, so it resets when the server restarts."""

    def __init__(self, limit):
        self.limit, self.day, self.counts = limit, None, {}

    def allow(self, key):
        today = dt.date.today()
        if today != self.day:
            self.day, self.counts = today, {}
        self.counts[key] = self.counts.get(key, 0) + 1
        return self.counts[key] <= self.limit

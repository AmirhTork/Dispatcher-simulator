from typing import List

class Process:
    def __init__(self, name: str, arrival: int, burst: int, priority: int):
        self.name = name
        self.arrival = int(arrival)
        self.burst = int(burst)
        self.remaining = int(burst)
        self.priority = int(priority)
        self.start_times: List[int] = []
        self.finish_times: List[int] = []
        self.complete_time = None

    def first_start(self):
        return self.start_times[0] if self.start_times else None

    def reset(self):
        self.remaining = int(self.burst)
        self.start_times = []
        self.finish_times = []
        self.complete_time = None

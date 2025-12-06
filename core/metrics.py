import copy
from typing import List
from .process import Process

def compute_metrics(processes: List[Process]) -> dict:
    """
    Robust metrics: uses last finish_time as completion and first start_time as response.
    Ensures non-negative values. Returns averages.
    """
    n = len(processes)
    if n == 0:
        return {"Avg TAT": 0.0, "Avg Waiting": 0.0, "Avg Response": 0.0}

    total_tat = total_wait = total_resp = 0.0
    for p in processes:
        finish = p.finish_times[-1] if p.finish_times else (p.arrival + p.burst)
        tat = finish - p.arrival
        wait = tat - p.burst
        resp = (p.start_times[0] - p.arrival) if p.start_times else 0
        if tat < 0: tat = 0
        if wait < 0: wait = 0
        if resp < 0: resp = 0
        total_tat += tat
        total_wait += wait
        total_resp += resp

    return {"Avg TAT": round(total_tat / n, 2), "Avg Waiting": round(total_wait / n, 2), "Avg Response": round(total_resp / n, 2)}

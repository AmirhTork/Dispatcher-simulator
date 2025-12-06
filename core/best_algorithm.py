import copy
from typing import List
from .process import Process
from .algorithms import (fcfs, sjf_non_preemptive, lpt_non_preemptive,
                         priority_non_preemptive, priority_preemptive, srt, round_robin)
from .metrics import compute_metrics

def best_algorithm(processes: List[Process], algorithms: List[str], quantum: int=2, higher_priority: bool=True):
    """
    Returns (best_alg_name, dict_of_metrics_for_all_algs)
    Best is chosen by lowest Avg Waiting (tie-breaker: Avg TAT).
    """
    mapping = {
        "FCFS": fcfs,
        "SJF": sjf_non_preemptive,
        "LPT": lpt_non_preemptive,
        "Priority NP": lambda p: priority_non_preemptive(p, higher_priority_number_means_higher=higher_priority),
        "Priority P": lambda p: priority_preemptive(p, higher_priority_number_means_higher=higher_priority),
        "SRT": srt,
        "Round Robin": lambda p: round_robin(p, quantum)
    }

    results = {}
    for alg in algorithms:
        if alg not in mapping:
            continue
        procs_copy = [copy.deepcopy(proc) for proc in processes]
        func = mapping[alg]
        res = func(procs_copy)
        results[alg] = compute_metrics(res)

    # select best by Avg Waiting, tie by Avg TAT
    if not results:
        return None, {}
    best = min(results.items(), key=lambda kv: (kv[1]["Avg Waiting"], kv[1]["Avg TAT"]))
    return best[0], results

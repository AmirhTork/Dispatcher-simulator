# app/worker.py
from PyQt5.QtCore import QThread, pyqtSignal
import copy
from typing import List, Dict
from core.process import Process
from core.algorithms import (fcfs, sjf_non_preemptive, lpt_non_preemptive,
                             priority_non_preemptive, priority_preemptive, srt, round_robin)
from core.metrics import compute_metrics

class Worker(QThread):
    # emits: metrics_all (dict), gantt_results (dict), compute_best_only (bool)
    finished = pyqtSignal(object, object, bool)

    def __init__(self, processes: List[Process], selected_algs: List[str],
                 quantum: int, compute_best_only: bool, higher_priority: bool=True):
        super().__init__()
        # caller will pass Process *instances* (not copies)
        self.processes = processes
        self.selected_algs = selected_algs
        self.quantum = quantum
        self.compute_best_only = compute_best_only
        self.higher_priority = higher_priority

    def run(self):
        metrics_all: Dict[str, dict] = {}
        gantt_results: Dict[str, List[Process]] = {}

        # mapping to algorithm functions
        mapping = {
            "FCFS": fcfs,
            "SJF": sjf_non_preemptive,
            "LPT": lpt_non_preemptive,
            "Priority NP": lambda p: priority_non_preemptive(p, higher_priority_number_means_higher=self.higher_priority),
            "Priority P": lambda p: priority_preemptive(p, higher_priority_number_means_higher=self.higher_priority),
            "SRT": srt,
            "Round Robin": lambda p: round_robin(p, self.quantum)
        }

        # 1) compute full results for ALL selected algorithms (so metrics table is complete)
        for alg in self.selected_algs:
            func = mapping.get(alg)
            if not func:
                continue
            # operate on a deep copy of original processes so each alg is independent
            procs_copy = [copy.deepcopy(proc) for proc in self.processes]
            try:
                res = func(procs_copy)
            except Exception as e:
                # On unexpected failure, put empty metrics and continue
                metrics_all[alg] = {"Avg TAT": 0.0, "Avg Waiting": 0.0, "Avg Response": 0.0}
                gantt_results[alg] = []
                continue

            metrics_all[alg] = compute_metrics(res)
            gantt_results[alg] = res

        # 2) If compute_best_only: choose best algorithm (by Avg Waiting, tie-breaker Avg TAT),
        #    but keep metrics_all for the full table. For plotting only return the best gantt.
        if self.compute_best_only and metrics_all:
            # pick best (Avg Waiting then Avg TAT)
            best_alg = min(metrics_all.items(), key=lambda kv: (kv[1]["Avg Waiting"], kv[1]["Avg TAT"]))[0]
            best_gantt = gantt_results.get(best_alg, [])
            # reduce gantt_results to only best for plotting
            gantt_results = {best_alg: best_gantt}

        # emit results back to GUI
        self.finished.emit(metrics_all, gantt_results, self.compute_best_only)

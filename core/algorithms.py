from collections import deque
import copy
from .process import Process
from typing import List


def fcfs(processes: List[Process]) -> List[Process]:
    procs = sorted(processes, key=lambda p: p.arrival)
    time = 0
    ready = []
    while procs or ready:
        while procs and procs[0].arrival <= time:
            ready.append(procs.pop(0))
        if not ready:
            time = procs[0].arrival
            continue
        p = ready.pop(0)
        start = max(time, p.arrival)
        p.start_times.append(start)
        finish = start + p.burst
        p.finish_times.append(finish)
        p.complete_time = finish
        time = finish
    return processes

def sjf_non_preemptive(processes: List[Process]) -> List[Process]:
    procs = sorted(processes, key=lambda p: p.arrival)
    ready = []
    time = 0
    while procs or ready:
        while procs and procs[0].arrival <= time:
            ready.append(procs.pop(0))
        if not ready:
            time = procs[0].arrival
            continue
        ready.sort(key=lambda p: p.burst)
        p = ready.pop(0)
        start = max(time, p.arrival)
        p.start_times.append(start)
        finish = start + p.burst
        p.finish_times.append(finish)
        p.complete_time = finish
        time = finish
    return processes

def lpt_non_preemptive(processes: List[Process]) -> List[Process]:
    procs = sorted(processes, key=lambda p: p.arrival)
    ready = []
    time = 0
    while procs or ready:
        while procs and procs[0].arrival <= time:
            ready.append(procs.pop(0))
        if not ready:
            time = procs[0].arrival
            continue
        ready.sort(key=lambda p: -p.burst)
        p = ready.pop(0)
        start = max(time, p.arrival)
        p.start_times.append(start)
        finish = start + p.burst
        p.finish_times.append(finish)
        p.complete_time = finish
        time = finish
    return processes

def priority_non_preemptive(processes: List[Process], higher_priority_number_means_higher=True) -> List[Process]:
    procs = sorted(processes, key=lambda p: p.arrival)
    ready = []
    time = 0
    while procs or ready:
        while procs and procs[0].arrival <= time:
            ready.append(procs.pop(0))
        if not ready:
            time = procs[0].arrival
            continue
        ready.sort(key=lambda p: p.priority, reverse=higher_priority_number_means_higher)
        p = ready.pop(0)
        start = max(time, p.arrival)
        p.start_times.append(start)
        finish = start + p.burst
        p.finish_times.append(finish)
        p.complete_time = finish
        time = finish
    return processes

def priority_preemptive(processes: List[Process], higher_priority_number_means_higher=True) -> List[Process]:
    procs = sorted(processes, key=lambda p: p.arrival)
    ready = []
    time = 0
    running = None
    while procs or ready or running:
        while procs and procs[0].arrival <= time:
            ready.append(procs.pop(0))
        if running and ready:
            candidate = max(ready, key=lambda p: p.priority) if higher_priority_number_means_higher else min(ready, key=lambda p: p.priority)
            if (higher_priority_number_means_higher and candidate.priority > running.priority) or (not higher_priority_number_means_higher and candidate.priority < running.priority):
                running.finish_times.append(time)
                ready.append(running)
                running = None
        if not running and ready:
            ready.sort(key=lambda p: p.priority, reverse=higher_priority_number_means_higher)
            running = ready.pop(0)
            running.start_times.append(time)
        if not running:
            if procs:
                time = procs[0].arrival
            else:
                break
        else:
            time += 1
            running.remaining -= 1
            if running.remaining == 0:
                running.finish_times.append(time)
                running.complete_time = time
                running = None
    return processes

def srt(processes: List[Process]) -> List[Process]:
    procs = sorted(processes, key=lambda p: p.arrival)
    ready = []
    time = 0
    running = None
    while procs or ready or running:
        while procs and procs[0].arrival <= time:
            ready.append(procs.pop(0))
        if running and ready:
            shortest = min(ready, key=lambda p: p.remaining)
            if shortest.remaining < running.remaining:
                running.finish_times.append(time)
                ready.append(running)
                running = None
        if not running and ready:
            ready.sort(key=lambda p: p.remaining)
            running = ready.pop(0)
            running.start_times.append(time)
        if not running:
            if procs:
                time = procs[0].arrival
            else:
                break
        else:
            time += 1
            running.remaining -= 1
            if running.remaining == 0:
                running.finish_times.append(time)
                running.complete_time = time
                running = None
    return processes

def round_robin(processes: List[Process], quantum: int) -> List[Process]:
    procs = sorted(processes, key=lambda p: p.arrival)
    ready = deque()
    time = 0
    while procs or ready:
        while procs and procs[0].arrival <= time:
            ready.append(procs.pop(0))
        if not ready:
            if procs:
                time = procs[0].arrival
                continue
            else:
                break
        p = ready.popleft()
        p.start_times.append(time)
        run_time = min(quantum, p.remaining)
        time += run_time
        p.remaining -= run_time
        p.finish_times.append(time)
        while procs and procs[0].arrival <= time:
            ready.append(procs.pop(0))
        if p.remaining > 0:
            ready.append(p)
        else:
            p.complete_time = time
    return processes

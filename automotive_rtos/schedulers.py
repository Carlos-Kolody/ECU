from __future__ import annotations

from abc import ABC, abstractmethod
from collections import deque

from automotive_rtos.models import ProcessControlBlock, ProcessState, ScheduleEvent


class Scheduler(ABC):
    name: str

    @abstractmethod
    def run(self, processes: list[ProcessControlBlock]) -> tuple[list[ScheduleEvent], list[ProcessControlBlock]]:
        raise NotImplementedError

    @staticmethod
    def _finalize_tick(process: ProcessControlBlock, clock: int, events: list[ScheduleEvent], note: str = "") -> None:
        process.remaining_time -= 1
        events.append(
            ScheduleEvent(
                time=clock,
                pid=process.pid,
                process_name=process.name,
                state=process.state.value,
                remaining_time=process.remaining_time,
                note=note,
            )
        )
        if process.remaining_time <= 0:
            process.state = ProcessState.TERMINATED
            process.completion_time = clock + 1


class FifoScheduler(Scheduler):
    name = "FIFO"

    def run(self, processes: list[ProcessControlBlock]) -> tuple[list[ScheduleEvent], list[ProcessControlBlock]]:
        events: list[ScheduleEvent] = []
        clock = 0
        for process in sorted(processes, key=lambda item: (item.arrival_time, item.pid)):
            clock = max(clock, process.arrival_time)
            process.state = ProcessState.RUNNING
            if process.first_run_time is None:
                process.first_run_time = clock
            while process.remaining_time > 0:
                self._finalize_tick(process, clock, events, "ordem de chegada")
                clock += 1
        return events, processes


class RoundRobinScheduler(Scheduler):
    name = "Round Robin"

    def __init__(self, quantum: int = 2) -> None:
        self.quantum = quantum

    def run(self, processes: list[ProcessControlBlock]) -> tuple[list[ScheduleEvent], list[ProcessControlBlock]]:
        events: list[ScheduleEvent] = []
        clock = 0
        future = deque(sorted(processes, key=lambda item: (item.arrival_time, item.pid)))
        ready: deque[ProcessControlBlock] = deque()

        while future or ready:
            while future and future[0].arrival_time <= clock:
                arrived = future.popleft()
                arrived.state = ProcessState.READY
                ready.append(arrived)

            if not ready:
                clock = future[0].arrival_time
                continue

            process = ready.popleft()
            process.state = ProcessState.RUNNING
            if process.first_run_time is None:
                process.first_run_time = clock

            for _ in range(self.quantum):
                self._finalize_tick(process, clock, events, f"quantum={self.quantum}")
                clock += 1
                while future and future[0].arrival_time <= clock:
                    arrived = future.popleft()
                    arrived.state = ProcessState.READY
                    ready.append(arrived)
                if process.state == ProcessState.TERMINATED:
                    break

            if process.state != ProcessState.TERMINATED:
                process.state = ProcessState.READY
                ready.append(process)

        return events, processes


class PriorityScheduler(Scheduler):
    name = "Prioridade preemptivo"

    def run(self, processes: list[ProcessControlBlock]) -> tuple[list[ScheduleEvent], list[ProcessControlBlock]]:
        return _run_preemptive(processes, events_note="menor numero = maior prioridade", key=lambda item: (item.priority, item.deadline, item.pid))


class EdfScheduler(Scheduler):
    name = "EDF"

    def run(self, processes: list[ProcessControlBlock]) -> tuple[list[ScheduleEvent], list[ProcessControlBlock]]:
        return _run_preemptive(processes, events_note="deadline mais proximo primeiro", key=lambda item: (item.deadline, item.priority, item.pid))


def _run_preemptive(
    processes: list[ProcessControlBlock],
    events_note: str,
    key,
) -> tuple[list[ScheduleEvent], list[ProcessControlBlock]]:
    events: list[ScheduleEvent] = []
    clock = 0
    while any(process.state != ProcessState.TERMINATED for process in processes):
        ready = [
            process
            for process in processes
            if process.arrival_time <= clock and process.state != ProcessState.TERMINATED
        ]
        if not ready:
            clock += 1
            continue
        process = min(ready, key=key)
        process.state = ProcessState.RUNNING
        if process.first_run_time is None:
            process.first_run_time = clock
        Scheduler._finalize_tick(process, clock, events, events_note)
        for other in ready:
            if other.state == ProcessState.RUNNING:
                other.state = ProcessState.READY
        clock += 1
    return events, processes


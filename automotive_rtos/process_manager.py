from __future__ import annotations

from collections.abc import Iterable

from automotive_rtos.models import ProcessControlBlock, ProcessState


class ProcessManager:
    def __init__(self) -> None:
        self._next_pid = 1
        self._processes: dict[int, ProcessControlBlock] = {}

    def create_process(
        self,
        name: str,
        priority: int,
        execution_time: int,
        deadline: int,
        period: int,
        memory_pages: Iterable[int],
        arrival_time: int = 0,
    ) -> ProcessControlBlock:
        pcb = ProcessControlBlock(
            pid=self._next_pid,
            name=name,
            priority=priority,
            execution_time=execution_time,
            deadline=deadline,
            period=period,
            memory_pages=list(memory_pages),
            arrival_time=arrival_time,
        )
        pcb.state = ProcessState.READY
        self._processes[pcb.pid] = pcb
        self._next_pid += 1
        return pcb

    def terminate(self, pid: int) -> None:
        self._get(pid).state = ProcessState.TERMINATED

    def block(self, pid: int, until: int | None = None) -> None:
        process = self._get(pid)
        process.state = ProcessState.BLOCKED
        process.blocked_until = until

    def unblock(self, pid: int) -> None:
        process = self._get(pid)
        process.state = ProcessState.READY
        process.blocked_until = None

    def change_priority(self, pid: int, priority: int) -> None:
        self._get(pid).priority = priority

    def all(self) -> list[ProcessControlBlock]:
        return list(self._processes.values())

    def runnable_copies(self) -> list[ProcessControlBlock]:
        return [process.clone() for process in self._processes.values()]

    def _get(self, pid: int) -> ProcessControlBlock:
        try:
            return self._processes[pid]
        except KeyError as exc:
            raise ValueError(f"PID {pid} nao encontrado") from exc


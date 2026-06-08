from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ProcessState(str, Enum):
    NEW = "NOVO"
    READY = "PRONTO"
    RUNNING = "EXECUTANDO"
    BLOCKED = "BLOQUEADO"
    TERMINATED = "FINALIZADO"


@dataclass
class ProcessControlBlock:
    pid: int
    name: str
    priority: int
    execution_time: int
    deadline: int
    period: int
    memory_pages: list[int]
    state: ProcessState = ProcessState.NEW
    remaining_time: int = field(init=False)
    arrival_time: int = 0
    first_run_time: Optional[int] = None
    completion_time: Optional[int] = None
    blocked_until: Optional[int] = None

    def __post_init__(self) -> None:
        self.remaining_time = self.execution_time

    @property
    def waiting_time(self) -> Optional[int]:
        if self.completion_time is None:
            return None
        return self.completion_time - self.arrival_time - self.execution_time

    @property
    def response_time(self) -> Optional[int]:
        if self.first_run_time is None:
            return None
        return self.first_run_time - self.arrival_time

    @property
    def missed_deadline(self) -> bool:
        return self.completion_time is not None and self.completion_time > self.deadline

    def clone(self) -> "ProcessControlBlock":
        copy = ProcessControlBlock(
            pid=self.pid,
            name=self.name,
            priority=self.priority,
            execution_time=self.execution_time,
            deadline=self.deadline,
            period=self.period,
            memory_pages=list(self.memory_pages),
            arrival_time=self.arrival_time,
        )
        copy.state = self.state
        copy.remaining_time = self.remaining_time
        copy.first_run_time = self.first_run_time
        copy.completion_time = self.completion_time
        copy.blocked_until = self.blocked_until
        return copy


@dataclass(frozen=True)
class ScheduleEvent:
    time: int
    pid: int
    process_name: str
    state: str
    remaining_time: int
    note: str = ""


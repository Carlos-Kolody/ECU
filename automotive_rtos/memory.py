from __future__ import annotations

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class PageAccess:
    step: int
    page: int
    hit: bool
    frames: tuple[int, ...]
    replaced: int | None


class MemoryManager:
    def __init__(self, frames_count: int = 4) -> None:
        self.frames_count = frames_count

    def simulate_fifo(self, references: list[int]) -> tuple[list[PageAccess], int]:
        frames: deque[int] = deque()
        events: list[PageAccess] = []
        faults = 0
        for step, page in enumerate(references, start=1):
            replaced = None
            hit = page in frames
            if not hit:
                faults += 1
                if len(frames) >= self.frames_count:
                    replaced = frames.popleft()
                frames.append(page)
            events.append(PageAccess(step, page, hit, tuple(frames), replaced))
        return events, faults

    def simulate_lru(self, references: list[int]) -> tuple[list[PageAccess], int]:
        frames: list[int] = []
        events: list[PageAccess] = []
        faults = 0
        for step, page in enumerate(references, start=1):
            replaced = None
            hit = page in frames
            if hit:
                frames.remove(page)
                frames.append(page)
            else:
                faults += 1
                if len(frames) >= self.frames_count:
                    replaced = frames.pop(0)
                frames.append(page)
            events.append(PageAccess(step, page, hit, tuple(frames), replaced))
        return events, faults


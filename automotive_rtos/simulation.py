from __future__ import annotations

from dataclasses import dataclass

from automotive_rtos.memory import MemoryManager, PageAccess
from automotive_rtos.process_manager import ProcessManager
from automotive_rtos.resources import ResourceAllocator, demonstrate_race_condition, run_producer_consumer_demo
from automotive_rtos.schedulers import EdfScheduler, FifoScheduler, PriorityScheduler, RoundRobinScheduler, Scheduler


@dataclass(frozen=True)
class SchedulerReport:
    scheduler_name: str
    timeline: list[str]
    metrics: list[str]


def build_automotive_processes() -> ProcessManager:
    manager = ProcessManager()
    manager.create_process("ControleABS", priority=1, execution_time=4, deadline=7, period=10, memory_pages=[1, 2, 3])
    manager.create_process("InjecaoEletronica", priority=1, execution_time=5, deadline=9, period=12, memory_pages=[2, 4, 5])
    manager.create_process("AirbagMonitor", priority=0, execution_time=2, deadline=4, period=5, memory_pages=[6, 7])
    manager.create_process("Climatizacao", priority=4, execution_time=3, deadline=18, period=30, memory_pages=[8, 9])
    manager.create_process("TelemetriaCAN", priority=3, execution_time=4, deadline=16, period=20, memory_pages=[10, 2])
    manager.create_process("LoggerFlash", priority=5, execution_time=6, deadline=25, period=40, memory_pages=[11, 12, 1])
    return manager


def run_process_management_report() -> list[str]:
    manager = build_automotive_processes()
    lines = ["Gerencia de processos da ECU:"]
    for process in manager.all():
        lines.append(
            f"criado PID {process.pid:02d} {process.name:<18} prioridade={process.priority} estado={process.state.value} deadline={process.deadline}"
        )

    manager.block(6, until=3)
    lines.append("bloqueio: PID 06 LoggerFlash aguardando acesso seguro a FLASH ate t=3")
    manager.unblock(6)
    lines.append("desbloqueio: PID 06 LoggerFlash voltou para PRONTO")
    manager.change_priority(5, priority=2)
    lines.append("prioridade: PID 05 TelemetriaCAN mudou de prioridade 3 para 2")
    manager.terminate(4)
    lines.append("finalizacao: PID 04 Climatizacao foi FINALIZADO para economia de energia")
    lines.append("")
    lines.append("Tabela final:")
    for process in manager.all():
        lines.append(f"PID {process.pid:02d} {process.name:<18} prioridade={process.priority} estado={process.state.value}")
    return lines


def scheduler_by_choice(choice: str) -> Scheduler:
    schedulers: dict[str, Scheduler] = {
        "1": FifoScheduler(),
        "2": RoundRobinScheduler(quantum=2),
        "3": PriorityScheduler(),
        "4": EdfScheduler(),
    }
    return schedulers.get(choice, RoundRobinScheduler(quantum=2))


def run_scheduler_report(scheduler: Scheduler) -> SchedulerReport:
    manager = build_automotive_processes()
    events, completed = scheduler.run(manager.runnable_copies())
    timeline = [
        f"t={event.time:02d} | PID {event.pid:02d} {event.process_name:<18} | {event.state:<10} | restante={event.remaining_time} | {event.note}"
        for event in events
    ]
    metrics = []
    for process in sorted(completed, key=lambda item: item.pid):
        metrics.append(
            "PID {pid:02d} {name:<18} espera={wait:>2} resposta={response:>2} fim={finish:>2} deadline={deadline:>2} {status}".format(
                pid=process.pid,
                name=process.name,
                wait=process.waiting_time,
                response=process.response_time,
                finish=process.completion_time,
                deadline=process.deadline,
                status="PERDEU DEADLINE" if process.missed_deadline else "OK",
            )
        )
    return SchedulerReport(scheduler.name, timeline, metrics)


def compare_schedulers() -> list[SchedulerReport]:
    return [
        run_scheduler_report(FifoScheduler()),
        run_scheduler_report(RoundRobinScheduler(quantum=2)),
        run_scheduler_report(PriorityScheduler()),
        run_scheduler_report(EdfScheduler()),
    ]


def run_memory_report() -> tuple[list[str], list[str]]:
    manager = build_automotive_processes()
    references = [page for process in manager.all() for page in process.memory_pages]
    references += [2, 1, 6, 2, 10, 12, 1, 7]
    memory = MemoryManager(frames_count=4)
    fifo_events, fifo_faults = memory.simulate_fifo(references)
    lru_events, lru_faults = memory.simulate_lru(references)
    return (
        _format_memory_events("FIFO", fifo_events, fifo_faults),
        _format_memory_events("LRU", lru_events, lru_faults),
    )


def _format_memory_events(name: str, events: list[PageAccess], faults: int) -> list[str]:
    lines = [f"Substituicao de paginas {name}: faltas={faults}"]
    for event in events:
        result = "HIT" if event.hit else "FAULT"
        replaced = f" substituiu={event.replaced}" if event.replaced is not None else ""
        lines.append(f"passo={event.step:02d} pagina={event.page:02d} {result:<5} frames={list(event.frames)}{replaced}")
    return lines


def run_full_demo() -> list[str]:
    output: list[str] = []
    output.append("=== SIMULADOR RTOS AUTOMOTIVO ===")
    output.append("ECU simulada: freio ABS, injecao, airbag, telemetria, climatizacao e logger.")
    output.append("")
    output.append("--- Gerencia de processos ---")
    output.extend(run_process_management_report())
    output.append("")

    for report in compare_schedulers():
        output.append(f"--- Escalonador: {report.scheduler_name} ---")
        output.extend(report.timeline[:12])
        if len(report.timeline) > 12:
            output.append(f"... {len(report.timeline) - 12} eventos omitidos no resumo")
        output.extend(report.metrics)
        output.append("")

    unsafe, safe = demonstrate_race_condition(iterations=12000)
    output.append("--- Condicao de corrida e mutex ---")
    output.append(f"Sem mutex: odometro esperado=24000, obtido={unsafe}")
    output.append(f"Com mutex: odometro esperado=24000, obtido={safe}")
    output.append("")

    output.append("--- Produtor/Consumidor com semaforos ---")
    output.extend(run_producer_consumer_demo(duration=0.8)[:12])
    output.append("")

    allocator = ResourceAllocator()
    output.append("--- Deadlock: simulacao e prevencao ---")
    output.extend(allocator.unsafe_deadlock_demo())
    output.extend(allocator.ordered_prevention_demo())
    output.append("")

    fifo_lines, lru_lines = run_memory_report()
    output.append("--- Memoria virtual/paginada ---")
    output.extend(fifo_lines[:10])
    output.append("...")
    output.extend(lru_lines[:10])
    return output

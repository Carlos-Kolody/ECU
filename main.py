from __future__ import annotations

from automotive_rtos.resources import ResourceAllocator, demonstrate_race_condition, run_producer_consumer_demo
from automotive_rtos.simulation import (
    compare_schedulers,
    run_full_demo,
    run_memory_report,
    run_process_management_report,
    run_scheduler_report,
    scheduler_by_choice,
)


def print_block(lines: list[str], limit: int | None = None) -> None:
    selected = lines if limit is None else lines[:limit]
    for line in selected:
        print(line)
    if limit is not None and len(lines) > limit:
        print(f"... {len(lines) - limit} linhas omitidas")


def show_menu() -> None:
    print()
    print("=== ECU-RTOS | Simulador de Sistema Operacional de Tempo Real Automotivo ===")
    print("1. Rodar demonstracao completa")
    print("2. Demonstrar gerencia de processos")
    print("3. Comparar escalonadores")
    print("4. Rodar um escalonador especifico")
    print("5. Demonstrar concorrencia, semaforos e mutex")
    print("6. Demonstrar deadlock e prevencao")
    print("7. Demonstrar memoria paginada FIFO/LRU")
    print("0. Sair")


def show_scheduler_menu() -> str:
    print()
    print("Escolha o algoritmo:")
    print("1. FIFO")
    print("2. Round Robin")
    print("3. Prioridade preemptivo")
    print("4. EDF")
    return input("Opcao: ").strip()


def option_compare_schedulers() -> None:
    for report in compare_schedulers():
        print()
        print(f"--- {report.scheduler_name} ---")
        print_block(report.timeline)
        print("Metricas:")
        print_block(report.metrics)


def option_single_scheduler() -> None:
    scheduler = scheduler_by_choice(show_scheduler_menu())
    report = run_scheduler_report(scheduler)
    print()
    print(f"--- Linha do tempo: {report.scheduler_name} ---")
    print_block(report.timeline)
    print("Metricas:")
    print_block(report.metrics)


def option_concurrency() -> None:
    unsafe, safe = demonstrate_race_condition()
    print()
    print("--- Condicao de corrida ---")
    print(f"Sem mutex, duas threads alteram o odometro: esperado=40000, obtido={unsafe}")
    print(f"Com mutex, a regiao critica fica protegida: esperado=40000, obtido={safe}")
    print()
    print("--- Produtor/Consumidor com semaforos ---")
    print_block(run_producer_consumer_demo())


def option_deadlock() -> None:
    allocator = ResourceAllocator()
    print()
    print("--- Simulacao de deadlock ---")
    print_block(allocator.unsafe_deadlock_demo())
    print()
    print("--- Prevencao por ordem global de recursos ---")
    print_block(allocator.ordered_prevention_demo())


def option_memory() -> None:
    fifo, lru = run_memory_report()
    print()
    print_block(fifo)
    print()
    print_block(lru)


def main() -> None:
    while True:
        show_menu()
        choice = input("Opcao: ").strip()
        if choice == "1":
            print_block(run_full_demo())
        elif choice == "2":
            print_block(run_process_management_report())
        elif choice == "3":
            option_compare_schedulers()
        elif choice == "4":
            option_single_scheduler()
        elif choice == "5":
            option_concurrency()
        elif choice == "6":
            option_deadlock()
        elif choice == "7":
            option_memory()
        elif choice == "0":
            print("Encerrando simulador.")
            break
        else:
            print("Opcao invalida.")


if __name__ == "__main__":
    main()

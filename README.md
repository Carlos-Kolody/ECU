# ECU-RTOS: Simulador de Sistema Operacional de Tempo Real Automotivo

Projeto em Python para a Avaliativa Parcial 2 de Sistemas Operacionais de Tempo Real.

## Tema

O sistema simula uma ECU automotiva com tarefas de freio ABS, injecao eletronica, monitoramento de airbag, climatizacao, telemetria no barramento CAN e gravacao de logs em memoria flash.

## Como executar

Requisito: Python 3.10 ou superior.

```bash
python main.py
```

Para rodar uma demonstracao automatica, sem menu:

```bash
python demo.py
```

## Funcionalidades implementadas

- Gerencia de processos com PID, prioridade, tempo de execucao, estado, deadline e paginas de memoria.
- Criacao, finalizacao, bloqueio, desbloqueio e alteracao de prioridade via `ProcessManager`.
- Threads reais com `threading.Thread`.
- Concorrencia em sensores automotivos simultaneos.
- Regiao critica protegida com `threading.Lock`.
- Produtor/consumidor com `threading.Semaphore`.
- Simulacao de condicao de corrida no odometro.
- Simulacao de deadlock entre CAN e FLASH.
- Prevencao de deadlock por ordem global de alocacao de recursos.
- Escalonadores FIFO, Round Robin, Prioridade preemptivo e EDF.
- Metricas de tempo de espera, tempo de resposta, tempo de conclusao e perda de deadline.
- Gerenciamento de memoria paginada com substituicao FIFO e LRU.
- Interface de terminal com menu navegavel.

## Arquitetura dos arquivos

- `main.py`: interface de terminal.
- `demo.py`: demonstracao automatica para apresentacao.
- `automotive_rtos/models.py`: PCB, estados de processo e eventos de escalonamento.
- `automotive_rtos/process_manager.py`: gerencia de processos.
- `automotive_rtos/schedulers.py`: algoritmos de escalonamento.
- `automotive_rtos/resources.py`: threads, mutex, semaforos, CAN, corrida e deadlock.
- `automotive_rtos/memory.py`: substituicao de paginas FIFO e LRU.
- `automotive_rtos/simulation.py`: cenarios prontos e relatorios.

## Bibliotecas utilizadas

Somente bibliotecas padrao do Python:

- `threading`
- `time`
- `random`
- `collections`
- `dataclasses`
- `enum`

## Sugestao de apresentacao

1. Explicar que o projeto simula um RTOS embarcado automotivo.
2. Mostrar o menu com `python main.py`.
3. Rodar a comparacao dos escalonadores.
4. Explicar por que EDF e prioridade fazem sentido em tarefas criticas como airbag e ABS.
5. Demonstrar a condicao de corrida sem mutex e o resultado correto com mutex.
6. Demonstrar produtor/consumidor com sensores e ECU usando semaforos.
7. Demonstrar deadlock entre CAN e FLASH e a prevencao por ordem global de recursos.
8. Mostrar FIFO e LRU na memoria paginada.


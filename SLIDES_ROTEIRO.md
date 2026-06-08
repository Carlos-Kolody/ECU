# Roteiro de slides - ECU-RTOS

## Slide 1 - Titulo

ECU-RTOS: Simulador de Sistema Operacional de Tempo Real Automotivo

## Slide 2 - Objetivo

Simular conceitos de RTOS em uma ECU automotiva, demonstrando processos, escalonamento, concorrencia, sincronizacao, deadlock e memoria paginada.

## Slide 3 - Contexto automotivo

Tarefas simuladas: ControleABS, InjecaoEletronica, AirbagMonitor, TelemetriaCAN, Climatizacao e LoggerFlash.

## Slide 4 - Arquitetura do projeto

Mostrar os modulos: modelos, gerencia de processos, escalonadores, recursos compartilhados, memoria e interface.

## Slide 5 - Gerencia de processos

Cada processo possui PID, prioridade, tempo de execucao, estado, deadline, periodo e paginas de memoria.

Demonstrar criacao, bloqueio, desbloqueio, alteracao de prioridade e finalizacao.

## Slide 6 - Escalonadores

Algoritmos implementados: FIFO, Round Robin, Prioridade preemptivo e EDF.

Metricas exibidas: tempo de espera, tempo de resposta, tempo de conclusao e deadline perdido.

## Slide 7 - Threads e concorrencia

Sensores automotivos rodam em threads reais e produzem mensagens simultaneas para a ECU.

## Slide 8 - Mutex e semaforos

Mutex protege regioes criticas. Semaforos controlam o buffer produtor/consumidor entre sensores e ECU.

## Slide 9 - Deadlock

Cenario: uma tarefa segura CAN e espera FLASH, enquanto outra segura FLASH e espera CAN. A prevencao usa ordem global de recursos.

## Slide 10 - Memoria

Memoria paginada com quatro frames. Algoritmos de substituicao: FIFO e LRU.

## Slide 11 - Analise

EDF e Prioridade favorecem tarefas criticas. FIFO pode atrasar tarefas urgentes. Round Robin melhora alternancia, mas depende do quantum.

## Slide 12 - Conclusao

O simulador demonstra os principais conceitos de RTOS e conecta esses conceitos a um sistema embarcado automotivo realista.


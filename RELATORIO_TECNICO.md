# Relatorio Tecnico - ECU-RTOS

## Descricao do sistema

O ECU-RTOS e um simulador educacional de Sistema Operacional de Tempo Real aplicado a um sistema embarcado automotivo. O objetivo e demonstrar como um RTOS organiza tarefas criticas de uma ECU, como controle de ABS, injecao eletronica, monitoramento de airbag, telemetria CAN, climatizacao e registro em memoria flash.

## Arquitetura

O projeto foi separado por responsabilidade:

- Modelos: representam PCB, estados e eventos.
- Gerencia de processos: cria, bloqueia, desbloqueia, altera prioridade e finaliza processos.
- Escalonadores: implementam FIFO, Round Robin, Prioridade e EDF.
- Recursos compartilhados: simulam CAN, buffer de sensores, mutex, semaforos e deadlock.
- Memoria: simula substituicao de paginas por FIFO e LRU.
- Interface: menu de terminal e demonstracao automatica.

## Processos simulados

Cada tarefa possui PID, prioridade, tempo de execucao, estado, deadline, periodo e paginas de memoria. As tarefas principais sao:

- AirbagMonitor: prioridade maxima e deadline curto.
- ControleABS: tarefa critica de frenagem.
- InjecaoEletronica: controle periodico do motor.
- TelemetriaCAN: envio de dados no barramento CAN.
- Climatizacao: tarefa menos critica.
- LoggerFlash: gravacao de eventos em memoria flash.

## Algoritmos de escalonamento

FIFO executa tarefas por ordem de chegada. Round Robin divide a CPU em fatias de tempo, usando quantum 2. Prioridade preemptivo sempre escolhe a tarefa de maior prioridade. EDF escolhe a tarefa com deadline mais proximo, sendo adequado para sistemas de tempo real.

Complexidade: em cada decisao de escalonamento, os algoritmos preemptivos percorrem a lista de processos prontos, com custo O(n) por tick simulado. FIFO percorre a lista ordenada uma vez apos ordenacao, com custo O(n log n) para ordenar e O(t) para executar os ticks.

## Concorrencia e sincronizacao

O projeto usa threads reais para simular sensores simultaneos. Os sensores produzem mensagens e a ECU consome essas mensagens por um buffer compartilhado.

O buffer usa dois semaforos:

- Um semaforo controla espacos vazios.
- Outro semaforo controla itens preenchidos.

Um mutex protege a regiao critica do buffer. O odometro demonstra condicao de corrida quando duas threads atualizam o mesmo valor sem lock; depois, a versao com mutex corrige o problema.

## Deadlock

O deadlock e simulado quando uma tarefa bloqueia CAN e espera FLASH, enquanto outra bloqueia FLASH e espera CAN. A prevencao usa uma ordem global de alocacao: todas as tarefas devem pedir CAN antes de FLASH. Assim, evita-se espera circular.

## Gerenciamento de memoria

O simulador usa memoria paginada com quatro frames. Foram implementados dois algoritmos:

- FIFO: remove a pagina que entrou primeiro.
- LRU: remove a pagina menos usada recentemente.

A simulacao mostra hits, faltas de pagina, frames ocupados e pagina substituida.

## Analise de desempenho

O sistema exibe tempo de espera, tempo de resposta, tempo de finalizacao e perda de deadline. Essas metricas permitem comparar o impacto dos algoritmos. Em geral, EDF tende a favorecer deadlines curtos, enquanto Round Robin melhora alternancia entre tarefas, mas pode prejudicar tarefas criticas se o quantum nao for adequado.

## Dificuldades encontradas

Os principais desafios foram representar conceitos reais de RTOS em uma simulacao simples, demonstrar concorrencia de forma visivel no terminal e evitar que a simulacao de deadlock travasse o programa. Para isso, foram usados timeouts na deteccao de deadlock.

## Conclusao

O projeto demonstra os principais conceitos de sistemas operacionais de tempo real: processos, estados, escalonamento, concorrencia, exclusao mutua, semaforos, deadlock e memoria paginada. A tematica automotiva torna o exemplo proximo de sistemas embarcados reais, nos quais deadlines e prioridades sao essenciais.


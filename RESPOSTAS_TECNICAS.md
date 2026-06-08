# Respostas tecnicas para a apresentacao

## Qual algoritmo de escalonamento foi utilizado e por que?

Foram implementados FIFO, Round Robin, Prioridade preemptivo e EDF. EDF e especialmente adequado para tempo real porque escolhe a tarefa com deadline mais proximo. Prioridade preemptivo tambem e util em sistemas automotivos, pois tarefas criticas como airbag e ABS podem receber maior prioridade.

## Como ocorre a sincronizacao entre threads?

Sensores executam em threads reais e produzem mensagens para um buffer compartilhado. A ECU consome essas mensagens. O acesso ao buffer e sincronizado com semaforos e mutex.

## Onde existem regioes criticas?

As regioes criticas aparecem no buffer de sensores, no barramento CAN compartilhado e na atualizacao do odometro. Essas areas podem ser acessadas por mais de uma thread.

## Como o sistema evita condicao de corrida?

O sistema demonstra primeiro a falha sem mutex no odometro. Depois usa `threading.Lock` para garantir que somente uma thread por vez altere o valor compartilhado.

## Como o deadlock foi tratado?

O projeto simula deadlock entre CAN e FLASH. A prevencao usa ordem global de recursos: todas as tarefas devem solicitar CAN antes de FLASH. Isso elimina a espera circular.

## Como ocorre o gerenciamento de memoria?

Cada processo possui paginas de memoria. O simulador usa quatro frames e executa substituicao de paginas com FIFO e LRU, mostrando hits, faults e pagina removida.

## Qual a diferenca entre FIFO e LRU na memoria?

FIFO remove a pagina que entrou primeiro na memoria. LRU remove a pagina menos usada recentemente. Em muitos cenarios, LRU reduz faltas de pagina porque considera uso recente.

## Qual a complexidade dos algoritmos?

FIFO ordena processos por chegada, com custo O(n log n), e depois executa os ticks. Prioridade e EDF percorrem a lista de processos prontos em cada tick, com custo O(n) por decisao. FIFO/LRU de memoria percorrem a sequencia de referencias, com custo proporcional ao numero de acessos e ao numero de frames.

## Por que o tema automotivo combina com RTOS?

Sistemas automotivos embarcados possuem tarefas com deadlines e criticidade diferentes. Airbag e ABS precisam resposta rapida, enquanto climatizacao e logs podem esperar mais.


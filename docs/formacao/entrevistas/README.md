# Preparação para entrevistas • fundamentos e lógica

Responda em até dois minutos. Use um exemplo da oficina e diga o que mediria ou testaria. Dê 0 quando faltou a definição, 1 quando definiu o conceito e 2 quando deu definição, exemplo correto e evidência. Refaça as perguntas com pontuação inferior a 2.

| Pergunta | O que uma resposta completa deve demonstrar |
| --- | --- |
| O JAR compila, mas a API não sobe. Por onde começa? | Distingue build de execução, lê mensagem de início, verifica processo, log, configuração e banco. |
| Por que `localhost` muda de significado no Compose? | Identifica o namespace de rede do originador e usa DNS pelo nome de serviço para comunicação interna. |
| Como distingue conexão recusada, `401` e `502`? | Posiciona a falha antes de HTTP, no acesso da aplicação e na comunicação com upstream, respectivamente. |
| O que threads compartilham? | Explica memória do processo, pilhas separadas e necessidade de coordenar dados compartilhados. |
| Como transforma “só entrega após concluir” em teste? | Fixa estado e papel, define resultados e testa repetição sem duplicar histórico. |
| Quando usar mapa para consumo por peça? | Identifica o ID como chave, agrega os usos e explica custo e memória com pressupostos. |
| Por que dinheiro exige representação explícita? | Mostra subtotal e total com precisão e explica escala e regra de arredondamento quando necessária. |

**Simulação de cinco minutos.** Explique por que duas ordens podem disputar a última unidade, desenhe onde ocorre a verificação e descreva a observação que refutaria sua hipótese. Compare com [o fluxo de estoque](../diagramas/README.md#consumo-de-estoque).

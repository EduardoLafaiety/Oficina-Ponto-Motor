# Tickets de prática profissional

Os cenários são exercícios. Use branch e dados de estudo. Antes de implementar, anote o comportamento atual, hipóteses, critério de aceitação e como voltar ao estado anterior. Para encerrar, entregue um diff pequeno ou um relatório de investigação com evidências e peça uma revisão simulada.

| Ticket | Contexto e entrega | Critérios de aceite |
| --- | --- | --- |
| OF-01 • Busca por placa | A recepção digita placas com hífen. Refine o requisito, escreva teste e aplique no filtro da tela. | Busca por placa com e sem hífen, busca por nome preservada, estado vazio verificável e teclado funcional. |
| OF-02 • Entrega em duas abas | Uma aba antiga tenta entregar depois de outra. Reproduza em laboratório, relacione estado e histórico e revise o feedback. | Primeira tentativa 204, segunda 409, evento único e instrução de reconsulta. |
| OF-03 • Incidente de proxy | Raiz disponível e API retorna 502 durante inicialização simulada. Escreva diagnóstico, notas de comunicação e recuperação. | Linha do tempo, evidência de cada hipótese, causa ou incerteza explícita e dois status após recuperação. |
| OF-04 • Consulta custosa | Uma ordem acumula muitas versões. Use uma amostra sintética para medir a consulta por versão. Compare com carregamento em lote. | Mesmos itens e ordem, evidência de contagem de consultas e tempo, com tamanho da amostra documentado. |
| OF-05 • Revisão de acesso | Exercício defensivo de revisão do código de titularidade. Proponha regressão para preservar visibilidade restrita em um endpoint novo. | Matriz por papel e titularidade, teste automatizado e nenhuma exposição de dados de outras contas. |
| OF-06 • Serviço e contrato | Planeje um novo endpoint de leitura paginada para histórico e uma tela que navega as páginas. | Ordenação estável, limite de tamanho, escopo do cliente, vazio, erro, testes e contrato publicado no PR de treino. |
| OF-07 • Concorrência e refatoração | Isolar cálculo de quantidade restante mantendo o lançamento transacional. | Casos limite, testes existentes preservados e justificativa do que pertence ao banco. |
| OF-08 • Conflito no Git | Dois colegas editam em branches a mesma mensagem de erro com propósitos diferentes. Crie duas alterações locais e resolva o conflito. | Histórico explicável, ambas as intenções avaliadas, resultado conferido e comentário de review. |
| OF-09 • Pipeline | Em ambiente de treino, automatize testes com PostgreSQL e build web. | Migração executada, etapas falham quando um teste falha e artefatos identificados por commit. |
| OF-10 • Entrega em homologação | Elabore deploy, recuperação de banco e rollback com dados fictícios. | Smoke test, relatório de restauração, limites e passos acionáveis por outra pessoa. |

Consulte as [soluções dos capítulos](../solucoes/README.md) para aprender a forma de raciocinar. Para o desafio final, confira o [enunciado](desafio-final.md).

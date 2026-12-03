# Formação em engenharia de software • Oficina Ponto Motor

**Leitura contínua:** abra a apostila em [Word](Apostila-completa-Oficina-Ponto-Motor.docx) ou [PDF](Apostila-completa-Oficina-Ponto-Motor.pdf). O guia acompanha o projeto em 12 passos, com capturas reais do VS Code, trechos de código editáveis, exemplos, perguntas respondidas e uma demonstração completa.

Para recriar o Word, execute `gerar_apostila_passo_a_passo.py` com Python, `python-docx` e Pillow. As capturas usadas estão em [imagens-vscode](imagens-vscode/).

Estude o sistema que acompanha uma ordem de serviço da recepção à entrega. Você vai aprender a prever o comportamento de uma mudança, seguir os dados pelo sistema e demonstrar com evidências que a solução funciona.

## Comece aqui

1. Leia o [inventário técnico](00-roadmap/inventario-tecnico.md) com o mapa dos arquivos, a arquitetura, o contrato HTTP e as regras de negócio.
2. Use o [roadmap e a matriz de competências](00-roadmap/README.md) para planejar suas sessões e decidir quando avançar.
3. Faça o [capítulo sobre processos e execução](01-fundamentos-computacao/01-processos.md). Leia o código junto com a explicação e registre os resultados em notas próprias.
4. Faça os exercícios antes de abrir as [soluções comentadas](solucoes/README.md). Refaça os desafios com dados diferentes para comprovar que entendeu a regra.

## Capítulos publicados

| Módulo | Capítulo | Exercícios e desafios | Soluções |
| --- | --- | --- | --- |
| 01 • Fundamentos da computação | [1.1 Do arquivo ao processo](01-fundamentos-computacao/01-processos.md) | [Fixação](01-fundamentos-computacao/01-processos.md#14-exercícios-de-fixação) · [Desafios](01-fundamentos-computacao/01-processos.md#15-desafios-práticos) | [1.1](solucoes/01-01-processos.md) |
| 01 • Fundamentos da computação | [1.2 Redes, portas e HTTP](01-fundamentos-computacao/02-redes-http.md) | [Fixação](01-fundamentos-computacao/02-redes-http.md#14-exercícios-de-fixação) · [Desafios](01-fundamentos-computacao/02-redes-http.md#15-desafios-práticos) | [1.2](solucoes/01-02-redes-http.md) |
| 02 • Lógica de programação | [2.1 Decisões, tipos e algoritmos](02-logica-programacao/01-decisoes.md) | [Fixação](02-logica-programacao/01-decisoes.md#14-exercícios-de-fixação) · [Desafios](02-logica-programacao/01-decisoes.md#15-desafios-práticos) | [2.1](solucoes/02-01-decisoes.md) |
| 02 • Lógica de programação | [2.2 Coleções, subtotais e custo](02-logica-programacao/02-colecoes.md) | [Fixação](02-logica-programacao/02-colecoes.md#14-exercícios-de-fixação) · [Desafios](02-logica-programacao/02-colecoes.md#15-desafios-práticos) | [2.2](solucoes/02-02-colecoes.md) |

## Materiais de apoio

- [Manifesto de progresso](PROGRESSO.md) com os 17 módulos, integradores e ordem de produção.
- [Mapas e diagramas Mermaid](diagramas/README.md) da arquitetura, dos dados e dos fluxos.
- [Glossário](glossario/README.md) de vocabulário que você vai encontrar no código.
- [Entrevistas e avaliação oral](entrevistas/README.md) com critérios para corrigir sua própria resposta.
- [Tickets de prática profissional](18-desafios-integradores/tickets-iniciais.md) com evidências esperadas para aceite.
- [Enunciado do desafio final](18-desafios-integradores/desafio-final.md) com Angular, entregas e rubrica.

O laboratório usa o código-base do commit `f104749`. Os caminhos começam na raiz do repositório e os links levam aos arquivos originais. O [README da aplicação](../../README.md) tem os comandos de instalação e as contas **fictícias**. Trabalhe com o perfil `dev` e mantenha suas tentativas em uma branch de estudo ou pasta separada.

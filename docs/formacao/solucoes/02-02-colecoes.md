# Soluções • 2.2 Coleções, subtotais e custo

## Fixação

1. Peças = `2 × 189,90 = 379,80`. Mão de obra = `150,00`. Total = `529,80`.
2. `undefined` indica que o resultado ainda pode estar indisponível, por exemplo durante carregamento ou após erro. Array vazio significa que o filtro analisou os dados e nenhuma linha passou.
3. Conjunto para presença de IDs, mapa `ID → quantidade` para consulta por peça e lista para sequência de exibição.

## Iniciante

| Iteração | Subtotal em centavos | Peças | Mão de obra |
| ---: | ---: | ---: | ---: |
| Antes | — | 0 | 0 |
| 1 | 18990 | 18990 | 0 |
| 2 | 15000 | 18990 | 15000 |

O total é 33990. Com a lista vazia nenhuma passagem altera os acumuladores e o total fica 0. Teste ainda somente mão de obra, o que deixa o subtotal de peças em 0.

## Intermediário

Exemplo didático autocontido. A normalização de hífen fica restrita ao critério de placa.

```javascript
const texto = valor => valor.toLocaleLowerCase('pt-BR').trim()
const placa = valor => texto(valor).replaceAll('-', '')
const encontra = (ordem, termo) =>
  texto(ordem.cliente).includes(texto(termo)) || placa(ordem.placa).includes(placa(termo))

const ana = { placa: 'BRA2E19', cliente: 'Ana Ribeiro' }
const diego = { placa: 'DXP4K82', cliente: 'Diego Almeida' }

console.assert([ana, diego].filter(item => encontra(item, 'BRA-2E19')).length === 1)
console.assert(encontra(ana, 'bra2e19'))
console.assert(encontra(ana, 'ana'))
console.assert(encontra(diego, ''))
console.assert(!encontra(diego, 'BRA-2E19'))
```

Esse desenho didático trata busca de placa por substring. Para aceitar busca exata, escolha igualdade para o critério de placa e defina o comportamento do termo vazio separadamente. Evite normalizar nomes de clientes com regras de placas.

## Avançado

Exemplo didático autocontido com mapa por peça:

```javascript
const registros = [{ id: 7, versao: 1, qtd: 1 }, { id: 7, versao: 2, qtd: 2 }]
const usadoPorPeca = new Map()
for (const registro of registros) {
  usadoPorPeca.set(registro.id, (usadoPorPeca.get(registro.id) ?? 0) + registro.qtd)
}
const dentroDoAprovado = (id, quantidade, aprovada) =>
  (usadoPorPeca.get(id) ?? 0) + quantidade <= aprovada

console.assert(usadoPorPeca.get(7) === 3)
console.assert(dentroDoAprovado(7, 1, 4))
console.assert(!dentroDoAprovado(7, 2, 4))
```

O agrupamento ignora versão na chave deliberadamente. O limite é cumulativo por ordem e peça. A aplicação real agrega em SQL e sincroniza alterações pela ordem. Este exemplo isola o cálculo com dados de uma única ordem e pressupõe quantidade positiva validada.

## Profissional

1. Gere três listas sintéticas determinísticas, com 1.000, 10.000 e 100.000 objetos, fora do trecho cronometrado.
2. Use o mesmo termo e etapa. Faça aquecimento, rode ao menos dez vezes por dataset e ordene as durações obtidas por `performance.now()` para obter a mediana.
3. Registre quantidade filtrada, versão do runtime e ambiente. Se o custo subir, separe filtragem de criação dos objetos e renderização.
4. Num experimento HTTP independente, registre bytes recebidos e tempo de resposta. Em amostra suficientemente grande, compare com paginação e filtro no servidor sob o mesmo escopo de autorização.

A conclusão aceitável cita resultados medidos e uma hipótese refutável. A ordem de crescimento orienta a próxima experiência, mas não prova qual parte domina o tempo de resposta. [Voltar ao capítulo](../02-logica-programacao/02-colecoes.md).

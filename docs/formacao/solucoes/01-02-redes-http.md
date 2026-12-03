# Soluções • 1.2 Redes, portas e HTTP

## Fixação

1. `http` é o esquema, `localhost` o host, `8081` a porta, `/api/orders` o caminho e `stage=ABERTA` a query. O símbolo `?` separa a query.
2. `401` é resposta HTTP. “Conexão recusada” indica falha anterior à resposta HTTP naquele destino. Primeiro confirme porta, serviço e endereço usados.
3. No host, o navegador usa a entrada publicada. Dentro da rede Compose, `api` resolve para o serviço e `8080` é sua porta interna. São duas conexões distintas.

## Iniciante

```powershell
curl.exe -i http://localhost:8081/
curl.exe -i http://localhost:8081/api/me
```

Compare código e tipo. Na raiz procure `200` e `text/html`. Na API, procure `401` e `application/problem+json`. O segundo resultado é evidência de que uma requisição chegou à fronteira de segurança. Se aparecer `502`, verifique se há atraso na inicialização do backend.

## Intermediário

Antes de entrar, a tela de login pode vir após `GET /api/me` com `401`. Ao autenticar em `POST /api/login`, o código reconsulta `/me`. A nova consulta em sessão válida volta `200`. Na captura, preserve apenas horário, método, caminho e status. O corpo de uma conta fictícia pode ser usado para estudar o contrato, e senha, cookie e token devem ficar fora do relatório.

## Avançado

| Ambiente | Navegador | Rota intermediária | Dependência da API |
| --- | --- | --- | --- |
| Compose | `http://localhost:8081` | Nginx `web:80` → `api:8080` | `db:5432` |
| Vite no host | `http://localhost:5173` | Vite → `localhost:8080` | `localhost:15432` → PostgreSQL `:5432` |

No primeiro, valide `compose.yaml` e `frontend/nginx.conf`. No segundo, leia `frontend/vite.config.ts` e o data source de `backend/src/main/resources/application.yaml`. Se alterou portas, derive o caminho a partir dos valores efetivos.

## Profissional

Exemplo de comunicação para o time: “Às 14h08, na instalação local, a raiz retornou 200 e GET /api/me retornou 502. A hipótese é falha entre o Nginx e a API. Estou cruzando os logs de web e api com o status dos serviços.”

Primeiro execute `docker compose ps` e `docker compose logs --tail=50 web api`. Se a API terminou por erro de conexão com o banco, a evidência desloca a investigação para `db`. Se a API estiver pronta, examine a resolução de `api` e a configuração de `proxy_pass`. Depois de corrigir, repita as duas chamadas e cite os status observados. [Voltar ao capítulo](../01-fundamentos-computacao/02-redes-http.md).

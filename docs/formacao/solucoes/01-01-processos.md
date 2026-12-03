# Soluções • 1.1 Do arquivo ao processo

## Fixação

1. `OficinaApplication.java` é fonte. `app.jar` é artefato de build, guardado em disco. JVM em execução é processo. A thread é uma linha de execução desse processo. O volume guarda os arquivos do banco fora do ciclo de vida da API.
2. A aplicação usa sessão no servidor, e o cliente guarda seu identificador. Reiniciar a JVM pode perder o estado da sessão. A ordem está em PostgreSQL, com arquivos mantidos no volume.
3. O primeiro comando usa o executável selecionado pelo PATH do host. O segundo inicia `java -version` dentro do serviço `api`, na imagem que contém JRE 21.

## Iniciante

```powershell
Get-Location
Test-Path backend/pom.xml
Get-ChildItem -Name
```

Se `Test-Path` disser `False`, leia o diretório atual antes de concluir que o projeto está incompleto. A saída esperada na raiz é `True` e uma lista contendo `backend`, `frontend` e `compose.yaml`. O POM descreve dependências e build, enquanto o Compose descreve serviços de execução.

## Intermediário

```powershell
java -version
docker compose exec -T api java -version
Select-String -Path backend/pom.xml -Pattern '<java.version>'
Select-String -Path backend/Dockerfile -Pattern '^FROM '
```

A linha do POM é `<java.version>21</java.version>`. O primeiro `FROM` contém `21-jdk` e participa do build. A imagem final usa `21-jre`. Colete a saída num terminal em que o Compose esteja ativo. Compare o papel das versões mesmo se a máquina local também usar 21.

## Avançado

Use `docker compose ps` para ver os serviços e `docker compose logs --tail=30 db api` para observar a sequência. A saúde declarada de `db` usa `pg_isready`. `api` depende desse resultado. A prontidão da API pede uma prova HTTP adicional. Por exemplo, `401` em `/api/me` com a stack saudável mostra que a cadeia HTTP respondeu. Registre a saída sem provocar a falha no seu banco de trabalho.

## Profissional

Runbook de exemplo:

1. Registre a hora, o comando e o caminho original do chamado.
2. Rode `Test-Path compose.yaml`. Se falso, corrija o diretório.
3. Rode `docker compose config --quiet`. Se falhar, leia a primeira mensagem e verifique a configuração.
4. Rode `docker compose ps`. Se a engine não responder, verifique Docker Desktop.
5. Se `db` estiver em inicialização, examine `docker compose logs --tail=30 db`.
6. Se `api` parar ou reiniciar, examine `docker compose logs --tail=30 api` e confirme o estado de `db`.
7. Se ambos estiverem ativos, consulte `curl.exe -i http://localhost:8081/api/me`.
8. Encerre com a camada localizada, evidência e próximo responsável. Corrija a hipótese se o status contrariar a previsão.

O runbook vale quando outra pessoa consegue seguir o caminho com uma saída real e chegar à mesma camada. Compare com o [capítulo](../01-fundamentos-computacao/01-processos.md).

# Deploy e produção — Sentempo

Este documento descreve o fluxo configurado em
[pipeline.yml](.github/workflows/pipeline.yml) e [compose.prod.yml](compose.prod.yml).
Não confirma que uma branch já foi publicada: commit e push da branch do estudo
não executam o deploy de produção.

## Fluxo atual

1. Pull requests para `main` e pushes em `main` executam testes do backend,
   testes/lint/build do frontend e builds Docker. O backend é verificado também
   em PostgreSQL exclusivo para testes.
2. Em `main`, após os checks, o workflow publica as imagens de backend e frontend
   no GitHub Container Registry (GHCR), com tags `latest` e SHA curto do commit.
3. O job de deploy roda em um **runner self-hosted Linux X64**, no ambiente
   `production`. Ele copia o Compose para `/opt/sentempo`, atualiza `VERSAO` no
   `.env` existente, baixa as imagens e executa `docker compose up -d`.
4. O healthcheck consulta `http://127.0.0.1:8080/api/saude` por até 60 segundos.

O workflow atual **não usa uma ação de deploy via SSH nem os secrets
`SERVIDOR_*`**. SSH pode ser usado pela equipe para manutenção, mas não é o
mecanismo de deploy implementado no pipeline.

## Requisitos do ambiente

- Runner self-hosted com as labels `Linux` e `X64`, acesso ao Docker e permissão
  de escrita em `/opt/sentempo`.
- Ambiente `production` configurado no GitHub, com as regras de acesso adotadas
  pela equipe. Os jobs de publicação e deploy usam `GITHUB_TOKEN` para o GHCR.
- Arquivo `/opt/sentempo/.env` configurado a partir de [.env.exemplo](.env.exemplo),
  com credenciais próprias do ambiente, URL do banco, chave JWT, CORS e `VERSAO`.
  O pipeline preserva o arquivo e altera apenas a versão.

As imagens usadas são `ghcr.io/${OWNER}/sentempo-backend:${VERSAO}` e
`ghcr.io/${OWNER}/sentempo-frontend:${VERSAO}`. O Compose assume `italoptes` e
`latest` quando essas variáveis não são fornecidas; o pipeline informa o owner
do repositório e o SHA publicado.

O PostgreSQL usa o volume persistente `sentempo_dados_postgres`. O proxy Nginx do
frontend expõe apenas `127.0.0.1:8080` no Compose de produção. Domínio, certificado
e proxy HTTPS externo dependem da configuração do host e não são provisionados
por esse Compose.

## Migrações e o novo estudo

O [script de inicialização](backend/iniciar.sh) executa `alembic upgrade head`
antes de iniciar a API. A migração `0006_estudo_audiovisual` adiciona as tabelas e
o contador da parte 3 sem converter os dados antigos. A `0007_audiovisual_nove`
habilita a V2 de nove tentativas, preserva a V1 arquivada e seu contador e
vincula as tentativas à versão da sessão. API e frontend devem ser publicados
juntos; páginas antigas recebem 409 ao tentar gravar e precisam ser atualizadas. As fotos selecionadas já
integram o build do frontend; o ZIP completo do OASIS não é necessário no servidor.

O código da parte 3 foi validado em bancos descartáveis. Antes da coleta oficial,
a equipe ainda deve revisar a versão, conferir o CSV e fazer um piloto separado
dos dados oficiais. Publicar o software não constitui aprovação do protocolo.

## Rollback e diagnóstico

Não há rollback automático. Se o healthcheck falhar, o job sinaliza erro, mas a
nova versão pode já estar em execução. Para voltar a uma imagem anterior,
configure `OWNER` conforme o repositório e use o SHA desejado:

```bash
cd /opt/sentempo
export VERSAO='SHA_DO_COMMIT_ANTERIOR'
docker compose -f compose.prod.yml pull
docker compose -f compose.prod.yml up -d
```

Voltar a imagem **não desfaz migrações**. Verifique a compatibilidade da versão
anterior com o banco; a migração 0007 não é compatível com gravações da API V1
e seu downgrade é recusado se houver sessões V2. O downgrade da 0006 também
é recusado se houver sessões audiovisuais,
para impedir perda da coleta. Preserve os backups e o volume do banco.

```bash
docker compose -f compose.prod.yml logs backend
docker compose -f compose.prod.yml logs banco
docker compose -f compose.prod.yml logs proxy
```

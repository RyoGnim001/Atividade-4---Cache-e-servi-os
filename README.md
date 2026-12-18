# API de Produtos e Categorias

API REST em Python 3.12 com FastAPI, SQLAlchemy, PostgreSQL e Redis. O PostgreSQL mantém os dados e o Redis guarda respostas de listagem e consulta individual por 5 minutos. Alterações invalidam o cache correspondente.

## Executar

Requer Docker e Docker Compose:

```bash
docker compose up --build
```

A API ficará disponível em `http://localhost:8000`; a documentação interativa fica em `http://localhost:8000/docs`. Os serviços expõem PostgreSQL em `localhost:5432` e Redis em `localhost:6379`. Na inicialização, a API garante três categorias (`Eletrônicos`, `Periféricos` e `Acessórios`) e cinco produtos de demonstração distribuídos entre elas. A carga é idempotente: reiniciar a API não duplica esses registros. O Redis mantém em cache as listagens e consultas individuais de categorias e produtos por 5 minutos; criar, atualizar ou excluir registros invalida as chaves afetadas.

Para consultar os dados de exemplo e preencher o cache Redis:

```bash
curl http://localhost:8000/api/produtos
curl http://localhost:8000/api/produtos/1
curl http://localhost:8000/api/categorias
curl http://localhost:8000/api/categorias/1
```

Repita um `GET` para consultar a resposta em cache. Depois crie, atualize ou exclua um registro e consulte novamente para observar a invalidação e a atualização do cache.

Para encerrar, use `docker compose down`. Os dados permanecem nos volumes; para removê-los, use `docker compose down -v`.

## Endpoints

Prefixo: `/api`

| Método | Caminho | Ação |
|---|---|---|
| GET | `/categorias` | Lista categorias |
| GET | `/categorias/{id}` | Consulta categoria |
| POST | `/categorias` | Cria categoria |
| PATCH | `/categorias/{id}` | Atualiza categoria parcialmente |
| DELETE | `/categorias/{id}` | Exclui categoria e seus produtos |
| GET | `/produtos` | Lista produtos |
| GET | `/produtos/{id}` | Consulta produto |
| POST | `/produtos` | Cria produto |
| PATCH | `/produtos/{id}` | Atualiza produto parcialmente |
| DELETE | `/produtos/{id}` | Exclui produto |

Exemplo de categoria:

```json
{
  "nome": "Eletrônicos",
  "descricao": "Dispositivos e acessórios"
}
```

Exemplo de produto:

```json
{
  "nome": "Teclado",
  "preco": 199.90,
  "categoria_id": 1
}
```

As tabelas são criadas automaticamente na inicialização. As URLs do banco e do Redis podem ser configuradas com `DATABASE_URL` e `REDIS_URL`.

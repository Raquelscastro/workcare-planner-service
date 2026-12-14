# Kanban de Estudo & Prática — `planner-service`

> [!TIP]
> **Como usar este Kanban com consistência**
> 1. **Limite de WIP (Work in Progress):** mantenha **no máximo 1 card** em `Em Progresso` por vez. Só puxe o próximo após validar na coluna `Revisão / Testes`.
> 2. **Ciclo de cada sessão:** ~30% estudo dos conceitos → ~60% implementação no código → ~10% validação (`pytest`, Swagger `/docs`, commit pequeno no Git).
> 3. **Commits atômicos:** faça 1 commit limpo por card concluído (`feat:`, `fix:`, `chore:`, `test:`).

---

## Visão Geral do Quadro

| Concluído (Base atual) | Em Progresso (WIP: 1) | A Fazer (Sprint 1) | Revisão / Testes | Backlog (Fases 3–6) |
| :--- | :--- | :--- | :--- | :--- |
| **C1** Setup Docker + `.env` + `config.py` | **F1-01** Corrigir fluxo de Login (`auth` + `employees`) | **F1-02** Blindar `get_db()` e transações | *(mova cards para cá antes de concluir)* | **F3-01** Domínio `clinics` vs `companies` |
| **C2** Pool `psycopg2` + `lifespan` | | **F1-03** JWT decode, `get_current_employee` e `/auth/me` | | **F3-02** CRUD completo de `employees` + RBAC |
| **C3** Migrations `0001` e `0002` (Alembic) | | **F2-01** Setup `pytest` + primeiros testes de `auth` | | **F4-01** Migration + módulo `positions` |
| **C4** Helpers `bcrypt` e JWT em `security.py` | | | | **F4-02** Migration + módulo `receptions` |
| | | | | **F5-01** Modelagem `schedule` + anti-conflito |
| | | | | **F5-02** Endpoints + filtros de `schedule` |
| | | | | **F6-01** Erros globais + logging estruturado |
| | | | | **F6-02** Dockerfile + README + checklist final |

---

## Concluído (Base já construída)

- [x] **C1** — Setup Docker (`docker-compose.yml`), `.env` e `pydantic-settings` (`app/config.py`)
- [x] **C2** — Pool de conexões `psycopg2` (`app/database.py`) e `lifespan` do FastAPI (`app/main.py`)
- [x] **C3** — Migrations iniciais `clinics` e `employees` no Alembic (`alembic/versions/0001_*`, `0002_*`)
- [x] **C4** — Helpers de hash (`bcrypt`) e geração de JWT (`PyJWT`) em `app/security.py`

---

## Em Progresso (WIP máximo: 1)

### `F1-01` — Diagnóstico e Correção do Fluxo de Login
- **Módulos:** `app/employees/repository.py`, `app/auth/*`, `app/main.py`
- **O que estudar:**
  - Imports entre módulos Python (`router → service → repository`).
  - SQL parametrizado seguro no `psycopg2` (`%s` para valores; cuidado ao montar strings de colunas).
  - Modelagem multi-tenant: impacto da constraint `UNIQUE (clinic_id, email)` na tabela `employees`.
- **Prática passo a passo:**
  - [ ] Corrigir o nome da classe em `app/employees/repository.py` para alinhar com o import em `app/auth/service.py` (`EmployeeRepository` vs `EmployeesRepository`).
  - [ ] Corrigir `AUTH_COLUMNS` e `get_by_id` em `app/employees/repository.py` para usar `PUBLIC_SQL` (string) em vez de `PUBLIC_COLUMNS` (lista Python).
  - [ ] Remover as aspas duplas sobrando no fim das queries (`WHERE email = %s"` e `WHERE id = %s"`).
  - [ ] Definir como o login trata `UNIQUE (clinic_id, email)` (ex.: incluir `clinic_id` no `LoginRequest` em `app/auth/schema.py` ou ajustar regra de unicidade).
  - [ ] Registrar `auth.router` em `app/main.py` via `app.include_router(...)` e adicionar `GET /health`.
  - [ ] Subir Postgres (`docker compose up -d`), rodar `alembic upgrade head`, criar 1 registro seed (clínica + funcionário) e testar `POST /auth/login` em `/docs`.
- **Critério de conclusão (DoD):** `uvicorn app.main:app --reload` sobe sem erros; `POST /auth/login` retorna `200` com JWT válido e `401` para credenciais erradas.

---

## A Fazer (Sprint 1 — Fundamentos & Testes)

### `F1-02` — Segurança do Pool de Conexões e Transações
- **Módulos:** `app/database.py`
- **O que estudar:**
  - Dependências com `yield` no FastAPI (`Depends(get_db)`).
  - Ciclo de transação no `psycopg2` (`commit`, `rollback`, `putconn`).
- **Prática passo a passo:**
  - [ ] Garantir em `get_db()` que, se `pool is None`, seja levantado um `RuntimeError` claro.
  - [ ] Validar o comportamento de `commit()` e `rollback()` quando uma rota levanta `HTTPException` ou erro inesperado.
- **Critério de conclusão (DoD):** Pool tratado defensivamente e rollback verificado em falha simulada.

### `F1-03` — Validação de JWT, `get_current_employee` e `GET /auth/me`
- **Módulos:** `app/security.py`, `app/auth/*`, `app/employees/repository.py`
- **O que estudar:**
  - `HTTPBearer` / `OAuth2PasswordBearer` no FastAPI.
  - Decodificação JWT com `PyJWT` (`ExpiredSignatureError`, `InvalidTokenError`, claim `sub`).
  - Controle de acesso por papel (`role IN ('admin', 'collaborator')`).
- **Prática passo a passo:**
  - [ ] Implementar `decode_access_token(token: str)` em `app/security.py`.
  - [ ] Criar dependência `get_current_employee` (decodifica token, busca via `get_by_id`, valida `is_active`).
  - [ ] Criar dependência `require_admin` para rotas restritas a administradores.
  - [ ] Criar rota `GET /auth/me` em `app/auth/router.py` usando schema público (sem `password_hash`).
- **Critério de conclusão (DoD):** `GET /auth/me` retorna `200` com token válido e `401` sem token / com token inválido ou expirado.

### `F2-01` — Suíte de Testes com `pytest` e `TestClient`
- **Módulos:** `tests/` (novo)
- **O que estudar:**
  - Fixtures e escopos em `tests/conftest.py`.
  - `fastapi.testclient.TestClient` e `app.dependency_overrides`.
  - Isolamento de banco de dados em testes (rollback por teste ou banco de teste dedicado).
- **Prática passo a passo:**
  - [ ] Criar `tests/conftest.py`, `tests/test_security.py` e `tests/test_auth.py`.
  - [ ] Testar unitariamente `hash_password` / `verify_password` e `create_access_token` / `decode_access_token`.
  - [ ] Testar via `TestClient`: `GET /health`, `POST /auth/login` (`200` e `401`) e `GET /auth/me` (`200` e `401`).
- **Critério de conclusão (DoD):** `pytest` roda e passa em todos os cenários sem depender de testes manuais no Swagger.

---

## Revisão / Testes

*(Mova o card atual para cá enquanto estiver revisando código, rodando `pytest` e preparando o commit.)*

---

## Backlog (Fases 3–6)

### Fase 3 — Domínios Principais (`clinics`/`companies` e `employees`)

#### `F3-01` — Alinhar `clinics` vs `companies` e Implementar CRUD
- **Módulos:** `app/companies/*`, `alembic/versions/`
- **O que estudar:** modelagem de domínio, validação Pydantic v2 (CNPJ, UF, CEP) e tratamento de `psycopg2.errors.UniqueViolation` (`409 Conflict`).
- **Prática passo a passo:**
  - [ ] Decidir se `app/companies/` gerencia a tabela `clinics` ou uma entidade separada (criar migration se nova tabela).
  - [ ] Implementar `schema.py`, `repository.py` (`RETURNING *`), `service.py` e `router.py` (`POST`, `GET`, `GET /{id}`, `PATCH /{id}`).
  - [ ] Escrever `tests/test_companies.py`.
- **Critério de conclusão (DoD):** CRUD protegido por autenticação, tratando duplicidade de CNPJ (`409`) e coberto por testes.

#### `F3-02` — Módulo `employees` Completo (Multi-tenant + RBAC)
- **Módulos:** `app/employees/*`
- **O que estudar:** isolamento por `clinic_id`, paginação (`LIMIT`/`OFFSET`) e soft delete (`is_active = false`).
- **Prática passo a passo:**
  - [ ] Criar schemas (`EmployeeCreate`, `EmployeeUpdate`, `EmployeeResponse` sem `password_hash`).
  - [ ] Expandir `app/employees/repository.py` (`create`, `list_by_clinic`, `update`, `set_active`).
  - [ ] Implementar regras em `app/employees/service.py` (hash da senha, isolamento por clínica).
  - [ ] Criar rotas em `app/employees/router.py` com `require_admin` e registrar em `app/main.py`.
  - [ ] Escrever `tests/test_employees.py` (`admin` vs `collaborator` `403`).
- **Critério de conclusão (DoD):** Apenas `admin` gerencia colaboradores da própria clínica; `collaborator` recebe `403`.

### Fase 4 — Estrutura Operacional (`positions` e `receptions`)

#### `F4-01` — Migration e Módulo `positions` (Cargos / Funções)
- **Módulos:** `alembic/versions/`, `app/positions/*`
- **O que estudar:** `FOREIGN KEY` (`ON DELETE RESTRICT` vs `CASCADE`), índices e reversibilidade de migrations.
- **Prática passo a passo:**
  - [ ] Criar migration Alembic da tabela `positions` ligada a `clinics`.
  - [ ] Testar `alembic upgrade head` e `alembic downgrade -1`.
  - [ ] Implementar `schema`, `repository`, `service`, `router` e `tests/test_positions.py`.
- **Critério de conclusão (DoD):** Migration reversível e CRUD coberto por `pytest`.

#### `F4-02` — Migration e Módulo `receptions` (Recepções / Unidades)
- **Módulos:** `alembic/versions/`, `app/receptions/*`
- **O que estudar:** queries com `JOIN` e consistência de padrões entre módulos.
- **Prática passo a passo:**
  - [ ] Criar migration da tabela `receptions` ligada a `clinics`.
  - [ ] Implementar `app/receptions/` completo, registrar router e criar `tests/test_receptions.py`.
- **Critério de conclusão (DoD):** CRUD isolado por clínica e validado por testes.

### Fase 5 — Coração do Negócio (`schedule`)

#### `F5-01` — Modelagem de `schedule` e Prevenção de Conflitos
- **Módulos:** `alembic/versions/`, `app/schedule/*`
- **O que estudar:** `TIMESTAMPTZ` (UTC), sobreposição de intervalos (`new_start < existing_end AND new_end > existing_start`) e locks (`SELECT ... FOR UPDATE` ou `EXCLUDE USING gist`).
- **Prática passo a passo:**
  - [ ] Criar migration da tabela de escalas/agendamentos (`clinic_id`, `employee_id`, `reception_id`, `position_id`, `starts_at`, `ends_at`, `status`).
  - [ ] Validar `ends_at > starts_at` no schema Pydantic.
  - [ ] Implementar detecção de conflito no `service.py` + `repository.py`.
  - [ ] Escrever testes de borda (horários encostados vs sobrepostos).
- **Critério de conclusão (DoD):** Conflitos bloqueados com `409 Conflict` e casos de borda testados.

#### `F5-02` — Consultas, Filtros por Data e Status de `schedule`
- **Módulos:** `app/schedule/*`
- **O que estudar:** filtros opcionais parametrizados em SQL puro e máquina de estados (`scheduled` → `confirmed` / `cancelled` / `completed`).
- **Prática passo a passo:**
  - [ ] Implementar listagem por janela de datas, `employee_id` e `reception_id`.
  - [ ] Implementar transição de status validada no `service.py`.
  - [ ] Completar `tests/test_schedule.py`.
- **Critério de conclusão (DoD):** Fluxo completo de agenda testado ponta a ponta.

### Fase 6 — Acabamento Profissional

#### `F6-01` — Padronização de Erros e Logging Estruturado
- **Módulos:** `app/main.py`, `app/exceptions.py` (novo)
- **O que estudar:** `@app.exception_handler` no FastAPI, exceções de domínio e logging/`opentelemetry-api`.
- **Prática passo a passo:**
  - [ ] Centralizar exceções de domínio (`NotFoundError`, `ConflictError`, `ForbiddenError`) e handlers globais em `app/main.py`.
  - [ ] Configurar logging estruturado.
- **Critério de conclusão (DoD):** Respostas de erro padronizadas sem vazar stacktrace.

#### `F6-02` — Dockerfile da API, Compose Completo e README
- **Módulos:** `Dockerfile` (novo), `docker-compose.yml`, `README.md` (novo)
- **O que estudar:** `Dockerfile` para Python/Uvicorn, análise estática (`ruff`/`mypy`) e documentação de onboarding.
- **Prática passo a passo:**
  - [ ] Criar `Dockerfile` e adicionar serviço `api` no `docker-compose.yml`.
  - [ ] Criar `README.md` com instruções de arquitetura, setup, migrations e `pytest`.
  - [ ] Validar ambiente do zero (`docker compose up` + `alembic upgrade head` + `pytest`).
- **Critério de conclusão (DoD):** Projeto sobe do zero e toda a suíte `pytest` passa.

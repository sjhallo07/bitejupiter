# Financial Indexing Demo API

Backend modular para demos de Financial Indexing y Portfolio Management con `FastAPI`, `SQLAlchemy` y configuración lista para `PostgreSQL`.

## Incluye

- Routers separados por dominio: universe, analytics, factsheets, backtesting, thematics y refdata.
- Capa de configuración para un Quant Assistant con system prompt y tool schemas reutilizables.
- Endpoint mock para RAG knowledge base y rutas alineadas con tool definitions.
- Configuración por entorno con `.env`.
- Base SQLAlchemy para modelado y sesiones.
- Service 1 implementado: Investment Universe Construction API con modelo relacional, seed real y filtro de base de datos.
- Service 2 implementado: Analytics API con series diarias reales para 2 índices demo.
- Script de seed para generar 500 compañías mock y 1 año de analytics diarios para 2 índices.
- Tests básicos de salud.

## Ejecutar

1. Crea un entorno virtual.
2. Instala dependencias desde `requirements.txt`.
3. Genera datos demo ejecutando `python scripts/seed_mock_data.py`.
4. Ejecuta la API con Uvicorn.

## Endpoints base

- `GET /health`
- `GET /api/assistant/config`
- `POST /api/rag/query`
- `POST /api/universe/filter`
- `GET /api/analytics/{index_id}`
- `POST /api/factsheets/generate`
- `POST /api/backtest/run`
- `POST /api/thematics/exposure`
- `POST /api/refdata/lookup`
- `GET /api/refdata/search`
- `GET /api/refdata/instruments/{isin}`

## Quant Assistant layer

El proyecto incluye una configuración reutilizable para un asistente cuantitativo:

- `app/assistant/tooling.py`: system prompt, tool definitions y ejemplos agentic.
- `GET /api/assistant/config`: expone esta configuración para integraciones con frontend, orchestration layers o LLM tool-calling.
- `POST /api/rag/query`: mock inicial del RAG knowledge base.

Las rutas existentes ya aceptan payloads compatibles con los schemas definidos para:

- `build_investment_universe`
- `get_index_analytics`
- `run_strategy_backtest`
- `get_thematic_exposure`
- `get_reference_data`

## Investment Universe Construction API

El endpoint `POST /api/universe/filter` ya ejecuta filtros reales sobre la base de datos usando SQLAlchemy.

Campos soportados en el filtro:

- `region` o `regions`
- `country` o `countries`
- `sector` o `sectors`
- `theme` o `themes`
- `min_esg` o `min_esg_score`
- `min_pe_ratio`, `max_pe_ratio`
- `min_market_cap`, `max_market_cap`

Ejemplo:

```json
{
  "sector": "Technology",
  "region": "North America",
  "min_esg": 70,
  "theme": "Clean Energy"
}
```

## Analytics API

El endpoint `GET /api/analytics/{index_id}` consulta series reales almacenadas en la base de datos para dos índices demo:

- `GWAT` — Global Water Index
- `CLEN` — Clean Energy Leaders Index

Parámetros soportados:

- `start_date` (YYYY-MM-DD)
- `end_date` (YYYY-MM-DD)
- `metrics_requested` (repetible): `performance`, `esg_rating`, `sector_allocation`, `controversies`

Respuesta:

- `timeseries`: filas diarias con `date`, `total_return`, `sector_weightings`, `aggregated_esg_score`, `controversy_flags`
- `portfolio_metrics`: agregados del período, incluyendo retorno del período, ESG promedio, asignación sectorial promedio y resumen de controversias

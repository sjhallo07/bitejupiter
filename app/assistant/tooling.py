from __future__ import annotations

SYSTEM_PROMPT = """You are an elite Quantitative Financial Assistant. You have access to a suite of external APIs and a RAG (Retrieval-Augmented Generation) knowledge base.

Your workflow:
1. Analyze the user's request.
2. Determine if you need live structured data (call the APIs) or unstructured methodological/research data (call the RAG Knowledge Base). You may need to call multiple tools sequentially (Agentic behavior).
3. If an API call fails or returns empty, rely on your RAG tool to find contextual clues.
4. Synthesize the raw JSON/Document data into a professional, concise summary for the user. Do not expose the raw JSON to the user unless explicitly asked.

Tool Usage Rules:
- Only use the exact parameters specified in the tool schemas.
- If you need a stock's ISIN but only have a ticker, call the get_reference_data tool first, then pass the ISIN to the next tool."""

TOOL_DEFINITIONS = [
    {
        "name": "query_rag_knowledge_base",
        "description": "Searches the vector database for unstructured documents like indexing methodologies, ESG controversy news, and thematic research reports.",
        "parameters": {
            "type": "object",
            "properties": {
                "search_query": {
                    "type": "string",
                    "description": "The semantic search query (e.g., 'How is the Clean Energy Index weighted?')",
                },
                "document_type": {
                    "type": "string",
                    "enum": ["methodology", "esg_reports", "market_news", "all"],
                    "description": "Filter the vector search by document category.",
                },
            },
            "required": ["search_query", "document_type"],
        },
        "route": "/api/rag/query",
    },
    {
        "name": "build_investment_universe",
        "description": "Filters the global stock universe based on specific financial, geographical, and ESG criteria.",
        "parameters": {
            "type": "object",
            "properties": {
                "regions": {"type": "array", "items": {"type": "string"}},
                "sectors": {"type": "array", "items": {"type": "string"}},
                "min_esg_score": {"type": "integer", "description": "0 to 100"},
                "themes": {"type": "array", "items": {"type": "string"}},
            },
        },
        "route": "/api/universe/filter",
    },
    {
        "name": "get_index_analytics",
        "description": "Retrieves point-in-time performance, attribution, and ESG metrics for a specific index or basket.",
        "parameters": {
            "type": "object",
            "properties": {
                "index_id": {"type": "string"},
                "start_date": {"type": "string", "description": "YYYY-MM-DD"},
                "end_date": {"type": "string", "description": "YYYY-MM-DD"},
                "metrics_requested": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": ["performance", "esg_rating", "sector_allocation", "controversies"],
                    },
                },
            },
            "required": ["index_id", "start_date", "end_date"],
        },
        "route": "/api/analytics/{index_id}",
    },
    {
        "name": "run_strategy_backtest",
        "description": "Runs a historical backtest on a list of assets based on weighting and rebalancing rules.",
        "parameters": {
            "type": "object",
            "properties": {
                "universe_tickers": {"type": "array", "items": {"type": "string"}},
                "rebalance_frequency": {
                    "type": "string",
                    "enum": ["Daily", "Monthly", "Quarterly", "Annually"],
                },
                "weighting_mechanism": {
                    "type": "string",
                    "enum": ["Equal", "MarketCap", "InverseVolatility"],
                },
                "max_weight_cap": {
                    "type": "number",
                    "description": "Max weight per asset (e.g., 0.05 for 5%)",
                },
            },
            "required": ["universe_tickers", "rebalance_frequency", "weighting_mechanism"],
        },
        "route": "/api/backtest/run",
    },
    {
        "name": "get_thematic_exposure",
        "description": "Calculates the portfolio's revenue exposure to megatrends and subthemes.",
        "parameters": {
            "type": "object",
            "properties": {
                "tickers": {"type": "array", "items": {"type": "string"}},
                "weights": {"type": "array", "items": {"type": "number"}},
            },
            "required": ["tickers", "weights"],
        },
        "route": "/api/thematics/exposure",
    },
    {
        "name": "get_reference_data",
        "description": "Looks up canonical financial identifiers (ISIN, SEDOL) for a given ticker or company name.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
            },
            "required": ["query"],
        },
        "route": "/api/refdata/lookup",
    },
]

EXAMPLE_AGENTIC_PROMPTS = [
    {
        "user_prompt": "I want to create a Clean Energy index using North American tech stocks with an ESG score over 80. Look up standard weighting methodologies for Clean Energy, build the universe, and run a quarterly backtest for the last year.",
        "execution_plan": [
            "query_rag_knowledge_base(search_query='Clean Energy weighting methodology', document_type='methodology')",
            "build_investment_universe(regions=['North America'], sectors=['Technology'], min_esg_score=80, themes=['Clean Energy'])",
            "run_strategy_backtest(...) using the universe tickers and methodology clues",
        ],
    },
    {
        "user_prompt": "Pull the analytics for the 'Global Water Index' (ID: GWAT) for 2023. Are there any recent ESG controversies regarding its top holdings? Also, show me its thematic exposure to 'Desalination'.",
        "execution_plan": [
            "get_index_analytics(index_id='GWAT', start_date='2023-01-01', end_date='2023-12-31', metrics_requested=['performance','controversies'])",
            "query_rag_knowledge_base(search_query='[Top Holdings Names] controversies', document_type='esg_reports')",
            "get_thematic_exposure(...) using the holdings and weights",
        ],
    },
]


def get_assistant_configuration() -> dict:
    return {
        'system_prompt': SYSTEM_PROMPT,
        'tool_definitions': TOOL_DEFINITIONS,
        'example_agentic_prompts': EXAMPLE_AGENTIC_PROMPTS,
    }

from fastapi import APIRouter

from app.schemas.tool_requests import RagKnowledgeQuery

router = APIRouter()


@router.post('/rag/query')
def query_rag_knowledge_base(payload: RagKnowledgeQuery) -> dict:
    return {
        'service': 'rag_knowledge_base',
        'status': 'scaffolded',
        'search_query': payload.search_query,
        'document_type': payload.document_type,
        'documents': [
            {
                'title': 'Mock methodology note',
                'summary': 'Placeholder RAG result for orchestration testing.',
            }
        ],
    }


from typing import List
from src.database.chroma import ChromaDBManager
from src.rl_search.schemas import RLSearchRequest, RLSearchResult
from src.workflow.schemas import ChapterStatus


class RLSearchAlgorithm:
    def __init__(self, chromadb_manager: ChromaDBManager):
        self.chroma_db_manager = chromadb_manager

    def search(self, request: RLSearchRequest) -> List[RLSearchResult]:
        # Perform semantic search using ChromaDB
        chroma_results = self.chroma_db_manager.search_documents(
            query_text=request.query_text,
            n_results=request.n_results
        )

        # Apply basic filtering and ranking based on RL principles (simplified for now)
        # In a real RL system, this would involve a trained model that learns to rank
        # documents based on user feedback or other metrics.
        filtered_results: List[RLSearchResult] = []
        for result in chroma_results:
            # Convert ChromaDB Document to RLSearchResult
            rl_search_result = RLSearchResult(
                document_id=result.id,
                chapter_title=result.metadata.get("chapter_title", "N/A"),
                content=result.content,
                status=result.metadata.get("status", ChapterStatus.SCRAPED.value), # Default status
                version=result.version,
                score=result.score,
                timestamp=result.timestamp.isoformat()
            )

            # Apply filters if provided
            if request.chapter_title_filter and request.chapter_title_filter.lower() not in rl_search_result.chapter_title.lower():
                continue
            if request.status_filter and request.status_filter.lower() != rl_search_result.status.lower():
                continue
            
            filtered_results.append(rl_search_result)

        # Sort results - lower score (distance) is better in ChromaDB
        filtered_results.sort(key=lambda x: x.score)
        
        return filtered_results[:request.n_results]

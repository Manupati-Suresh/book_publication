
from dotenv import load_dotenv
import os

from src.ai.writer.core import AIWriter
from src.ai.reviewer.core import AIReviewer
from src.workflow.core import BookPublicationWorkflow
from src.workflow.schemas import WorkflowRequest
from src.database.chroma import ChromaDBManager
from src.rl_search.core import RLSearchAlgorithm
from src.rl_search.schemas import RLSearchRequest


def main():
    # Load environment variables
    load_dotenv()

    # Initialize AI agents
    ai_writer = AIWriter()
    ai_reviewer = AIReviewer()

    # Initialize ChromaDB Manager
    chroma_db_manager = ChromaDBManager()

    # Initialize workflow
    workflow = BookPublicationWorkflow(
        ai_writer=ai_writer,
        ai_reviewer=ai_reviewer,
        chroma_db_manager=chroma_db_manager
    )

    # Define workflow request
    workflow_request = WorkflowRequest(
        url="https://en.wikisource.org/wiki/The_Gates_of_Morning/Book_1/Chapter_1",
        output_dir="./publication_output",
        take_screenshot=True,
        ai_iterations=1,
        human_review_iterations=1,
        editor_review_iterations=1,
        context_for_ai=(
            "The book is a fantasy novel, so the re-written content should maintain a fantastical and adventurous tone. "
            "Ensure character names and key plot points remain consistent. Adopt a descriptive and immersive style." 
        )
    )

    # Run the workflow
    print("Starting Book Publication Workflow...")
    response = workflow.run_workflow(workflow_request)
    print("Workflow Finished!")
    print(f"Message: {response.message}")
    print(f"Final Content Path: {response.final_content_path}")

    # Demonstrate RL Search Algorithm
    print("\nDemonstrating RL Search Algorithm...")
    rl_search = RLSearchAlgorithm(chromadb_manager=chroma_db_manager)
    search_request = RLSearchRequest(
        query_text="fantasy novel chapter",
        n_results=2,
        chapter_title_filter="The Gates of Morning",
        status_filter="published"
    )
    search_results = rl_search.search(search_request)

    if search_results:
        print("Search Results:")
        for i, res in enumerate(search_results):
            print(f"  Result {i+1}:\n    ID: {res.document_id}\n    Title: {res.chapter_title}\n    Status: {res.status}\n    Version: {res.version}\n    Score: {res.score}\n    Content Snippet: {res.content[:200]}...")
    else:
        print("No relevant documents found.")

    # Clean up workflow states for demonstration purposes
    # In a real application, you might want to keep these for auditing/versioning
    # for state in response.workflow_states:
    #     for version_path in state.version_history:
    #         if os.path.exists(version_path):
    #             os.remove(version_path)


if __name__ == "__main__":
    main()

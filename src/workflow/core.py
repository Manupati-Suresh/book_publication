
import os
import json
from datetime import datetime
from typing import Optional, List
import uuid

from src.scraper.core import scrape_chapter
from src.scraper.schemas import ScrapeRequest, ChapterContent
from src.ai.writer.core import AIWriter
from src.ai.reviewer.core import AIReviewer
from src.ai.schemas import AIRequest, AIResponse
from src.workflow.schemas import WorkflowRequest, WorkflowState, ChapterStatus, WorkflowResponse
from src.database.chroma import ChromaDBManager
from src.database.schemas import Document


class BookPublicationWorkflow:
    def __init__(
        self, 
        ai_writer: AIWriter,
        ai_reviewer: AIReviewer,
        chroma_db_manager: ChromaDBManager,
        workflow_state_dir: str = "./workflow_states" # Still keep for local JSON saving for now
    ):
        self.ai_writer = ai_writer
        self.ai_reviewer = ai_reviewer
        self.chroma_db_manager = chroma_db_manager
        self.workflow_state_dir = workflow_state_dir
        os.makedirs(self.workflow_state_dir, exist_ok=True)

    def _save_workflow_state(self, state: WorkflowState):
        # Save to JSON for local persistence/debug
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{state.chapter_title.replace(" ", "_").replace("/", "_")}_{timestamp}.json"
        filepath = os.path.join(self.workflow_state_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(state.model_dump_json(indent=4))
        state.version_history.append(filepath)

        # Save to ChromaDB
        doc_id = str(uuid.uuid4()) # Generate a unique ID for this version
        doc_content = state.model_dump_json() # Store the entire state as content
        doc_metadata = {
            "chapter_title": state.chapter_title,
            "status": state.current_status.value,
            "original_content_hash": hash(state.original_content), # Simple hash for content
            "version": len(state.version_history), # Use history length as a simple version
        }
        document = Document(id=doc_id, content=doc_content, metadata=doc_metadata, version=len(state.version_history), timestamp=state.last_updated)
        self.chroma_db_manager.add_document(document)
        
        return filepath

    def _load_latest_workflow_state(self, chapter_title: str) -> Optional[WorkflowState]:
        # Prioritize loading from ChromaDB
        # A more sophisticated RL search would be used here, but for now, we'll search by title
        # and assume the latest timestamped result is the "latest" version.
        search_results = self.chroma_db_manager.search_documents(query_text=chapter_title, n_results=10)
        
        latest_state = None
        latest_timestamp = None

        for result in search_results:
            try:
                state = WorkflowState.model_validate_json(result.content)
                if state.chapter_title == chapter_title: # Ensure it's the correct chapter
                    if latest_state is None or state.last_updated > latest_timestamp:
                        latest_state = state
                        latest_timestamp = state.last_updated
            except Exception as e:
                print(f"Error validating workflow state from ChromaDB result: {e}")
        
        if latest_state:
            return latest_state

        # Fallback to local JSON files if ChromaDB doesn't have it or an error occurred
        for filename in os.listdir(self.workflow_state_dir):
            if filename.startswith(chapter_title.replace(" ", "_").replace("/", "_")) and filename.endswith(".json"):
                filepath = os.path.join(self.workflow_state_dir, filename)
                try:
                    with open(filepath, "r") as f:
                        state_data = json.load(f)
                        state = WorkflowState(**state_data)
                        file_timestamp_str = filename.split("_")[-1].replace(".json", "")
                        file_timestamp = datetime.strptime(file_timestamp_str, "%Y%m%d%H%M%S")

                        if latest_state is None or file_timestamp > latest_timestamp:
                            latest_state = state
                            latest_timestamp = file_timestamp
                except Exception as e:
                    print(f"Error loading workflow state from {filepath}: {e}")
        return latest_state

    def run_workflow(self, request: WorkflowRequest) -> WorkflowResponse:
        # 1. Scraping
        scrape_req = ScrapeRequest(
            url=request.url,
            output_dir=request.output_dir,
            take_screenshot=request.take_screenshot
        )
        chapter_content = scrape_chapter(scrape_req)

        workflow_state = WorkflowState(
            chapter_title=chapter_content.title,
            original_content=chapter_content.content,
            current_status=ChapterStatus.SCRAPED,
        )
        self._save_workflow_state(workflow_state)
        print(f"Scraped chapter: {workflow_state.chapter_title}")

        # 2. AI Writing & Review Iterations
        current_content = workflow_state.original_content
        for i in range(request.ai_iterations):
            print(f"AI Writing Iteration {i+1}...")
            workflow_state.current_status = ChapterStatus.AI_WRITING_IN_PROGRESS
            self._save_workflow_state(workflow_state)

            ai_write_req = AIRequest(text_input=current_content, context=request.context_for_ai)
            ai_write_res = self.ai_writer.spin_chapter(ai_write_req)
            current_content = ai_write_res.generated_text
            workflow_state.ai_spun_content = current_content
            workflow_state.current_status = ChapterStatus.AI_WRITTEN
            self._save_workflow_state(workflow_state)
            print("AI Writing Complete.")

            print(f"AI Review Iteration {i+1}...")
            workflow_state.current_status = ChapterStatus.AI_REVIEW_IN_PROGRESS
            self._save_workflow_state(workflow_state)

            ai_review_req = AIRequest(text_input=current_content, context=request.context_for_ai)
            ai_review_res = self.ai_reviewer.review_text(ai_review_req)
            workflow_state.ai_critique = ai_review_res.critique
            workflow_state.current_status = ChapterStatus.AI_REVIEWED
            self._save_workflow_state(workflow_state)
            print(f"AI Review Complete. Critique: {workflow_state.ai_critique}")

        # Update content to the last AI spun content for subsequent steps
        final_ai_content = current_content

        # 3. Human-in-the-Loop Review
        for i in range(request.human_review_iterations):
            print(f"Human Review Iteration {i+1}...")
            workflow_state.current_status = ChapterStatus.HUMAN_REVIEW_PENDING
            self._save_workflow_state(workflow_state)
            print("Please review the content and provide feedback or edits. (Simulated)")
            human_input = input("Enter human feedback or 'approve' to proceed: ") 

            if human_input.lower() == "approve":
                workflow_state.human_feedback = "Approved by human."
            else:
                workflow_state.human_feedback = human_input
                workflow_state.human_edited_content = final_ai_content + "\n\n(Human edited: " + human_input + ")"
                current_content = workflow_state.human_edited_content
            
            workflow_state.current_status = ChapterStatus.HUMAN_REVIEWED
            self._save_workflow_state(workflow_state)
            print("Human Review Complete.")

        # 4. Editor Review
        for i in range(request.editor_review_iterations):
            print(f"Editor Review Iteration {i+1}...")
            workflow_state.current_status = ChapterStatus.EDITOR_REVIEW_PENDING
            self._save_workflow_state(workflow_state)
            print("Please review the content as an editor. (Simulated)")
            editor_input = input("Enter editor feedback or 'approve' to finalize: ")

            if editor_input.lower() == "approve":
                workflow_state.editor_feedback = "Approved by editor."
                workflow_state.current_status = ChapterStatus.FINALIZED
            else:
                workflow_state.editor_feedback = editor_input
                workflow_state.human_edited_content = (workflow_state.human_edited_content or final_ai_content) + "\n\n(Editor edited: " + editor_input + ")"
                current_content = workflow_state.human_edited_content
                workflow_state.current_status = ChapterStatus.HUMAN_REVIEWED
            
            self._save_workflow_state(workflow_state)
            print("Editor Review Complete.")
        
        # Finalize and Save
        if workflow_state.current_status != ChapterStatus.FINALIZED:
             workflow_state.current_status = ChapterStatus.FINALIZED
             self._save_workflow_state(workflow_state)

        # Save the final content to a file
        final_output_path = os.path.join(request.output_dir, f"{workflow_state.chapter_title.replace(" ", "_").replace("/", "_")}_final.txt")
        with open(final_output_path, "w", encoding="utf-8") as f:
            f.write(current_content)
        
        workflow_state.current_status = ChapterStatus.PUBLISHED
        self._save_workflow_state(workflow_state)

        print(f"Workflow complete for {workflow_state.chapter_title}. Final content saved to {final_output_path}")

        return WorkflowResponse(
            message="Workflow completed successfully!",
            chapter_title=workflow_state.chapter_title,
            final_content_path=final_output_path,
            workflow_states=[workflow_state]
        )

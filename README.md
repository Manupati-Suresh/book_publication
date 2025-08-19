# Automated Book Publication Workflow

This project demonstrates an automated workflow for publishing book chapters, incorporating web scraping, AI-driven content generation and review, human-in-the-loop iterations, and versioning with a vector database.

## Key Capabilities:

1.  **Scraping & Screenshots:** Fetches content and saves screenshots from a given web URL (e.g., Wikisource chapters).
2.  **AI Writing & Review:** Utilizes Large Language Models (LLMs) like Gemini for "spinning" (re-writing) chapter content and refining it through an AI Reviewer.
3.  **Human-in-the-Loop:** Facilitates multiple iterations with human input from writers, reviewers, and editors to refine content before finalization.
4.  **Agentic API:** Ensures seamless content flow and interaction between different AI agents.
5.  **Versioning & Consistency:** Stores all versions of content and workflow states in ChromaDB, enabling consistent retrieval and auditing using a simplified RL (Reinforcement Learning) search algorithm for intelligent content retrieval.

## Core Tools Used:

*   **Python:** Primary development language.
*   **Playwright:** For robust web scraping and capturing screenshots.
*   **LLMs (Google Gemini):** Integrated via LangChain for AI writing and reviewing tasks.
*   **ChromaDB:** A vector database used for efficient content versioning, storage, and retrieval.
*   **`python-dotenv`:** For managing environment variables securely.

## Project Structure:

```
book_publication/
├── src/
│   ├── ai/
│   │   ├── writer/
│   │   │   └── core.py (AI Writer logic)
│   │   └── reviewer/
│   │       └── core.py (AI Reviewer logic)
│   │   └── schemas.py (AI request/response schemas)
│   ├── scraper/
│   │   ├── core.py (Scraping logic)
│   │   └── utils.py (Scraping utility functions)
│   │   └── schemas.py (Scraping request/response schemas)
│   ├── database/
│   │   ├── chroma.py (ChromaDB manager)
│   │   └── schemas.py (Database schemas)
│   ├── rl_search/
│   │   ├── core.py (RL Search algorithm implementation)
│   │   └── schemas.py (RL Search request/response schemas)
│   └── workflow/
│       ├── core.py (Main workflow orchestration)
│       └── schemas.py (Workflow state and request/response schemas)
├── main.py (Entry point to run the workflow)
├── requirements.txt (Python dependencies)
└── .env (Environment variables - **DO NOT COMMIT**)
└── .gitignore (Files and directories to ignore in Git)
```

## Setup and Installation:

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd book_publication
    ```

2.  **Create a Python Virtual Environment (Recommended):**
    ```bash
    python -m venv .venv
    ```

3.  **Activate the Virtual Environment:**

    *   **On Windows:**
        ```bash
        .venv\Scripts\activate
        ```
    *   **On macOS/Linux:**
        ```bash
        source .venv/bin/activate
        ```

4.  **Install Python Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Install Playwright Browsers:**
    ```bash
    playwright install
    ```

6.  **Set up Google Gemini API Key:**

    *   Obtain a Google Gemini API key from [Google AI Studio](https://ai.google.dev/).
    *   Create a file named `.env` in the root directory of the project (the same directory as `main.py`).
    *   Add your API key to the `.env` file in the following format:
        ```
        GOOGLE_API_KEY="YOUR_API_KEY"
        ```
        Replace `YOUR_API_KEY` with your actual API key.

## How to Run the Workflow:

Once the setup is complete, you can run the main workflow:

```bash
python main.py
```

The script will:

*   Scrape content from the specified URL.
*   Perform AI writing and review iterations.
*   Prompt for human feedback (simulated via console input).
*   Save workflow states and final content, including versioning in ChromaDB.
*   Demonstrate content retrieval using the RL Search Algorithm.

Follow the prompts in your terminal to provide human and editor feedback during the workflow.

## Future Enhancements (Ideas):

*   Implement a proper RL model for intelligent content retrieval based on actual feedback loops.
*   Develop a web-based UI for human-in-the-loop interactions instead of console input.
*   Integrate more sophisticated natural language processing (NLP) techniques for AI content analysis and generation.
*   Add support for different output formats (e.g., PDF, EPUB).
*   Implement more robust error handling and logging.

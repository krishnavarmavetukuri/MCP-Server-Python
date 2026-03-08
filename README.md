# MCP AI Documentation Scraper

An **MCP (Model Context Protocol) project** that allows an AI agent to search official documentation, scrape relevant pages, clean the content, and generate answers using an LLM.

This project demonstrates a **Retrieval-Augmented Generation (RAG)** workflow using:

* MCP server tools
* Web search via Serper
* Web scraping
* OpenAI LLM for reasoning

---

# Project Architecture

The system follows this pipeline:

User Query
↓
MCP Client
↓
MCP Tool (`get_docs`)
↓
Search Official Documentation (Serper API)
↓
Fetch Webpages
↓
Clean HTML Content
↓
Return Documentation Context
↓
LLM Generates Final Answer

---

# Project Structure

```
mcp-docs-scraper/
│
├── mcp_server.py      # MCP server exposing documentation search tool
├── client.py          # MCP client that calls the tool and generates answers
├── utils.py           # Helper functions (HTML cleaning + LLM interaction)
├── .env               # API keys
└── README.md
```

---

# Requirements

* Python 3.10+
* `uv` package manager
* OpenAI API key
* Serper API key

---

# Installation

Initialize the project using **uv**:

```bash
uv init .
```

Install dependencies:

```bash
uv add python-dotenv trafilatura fastmcp openai httpx
```

---

# Environment Variables

Create a `.env` file in the project root:

```
OPENAI_API_KEY=your_openai_api_key
SERPER_API_KEY=your_serper_api_key
```

You can get a Serper API key from:

https://serper.dev

---

# Running the Project

Run the MCP client:

```bash
uv run client.py
```

The client will automatically:

* Start the MCP server
* Discover available tools
* Call the documentation retrieval tool
* Send the retrieved context to the LLM
* Generate a final answer

Example output:

```
Available tools: ['get_docs']

ANSWER:
To publish a package with uv on GitLab you can follow these steps...

SOURCE: https://docs.astral.sh/uv/...
SOURCE: https://docs.astral.sh/uv/...
```

---

# Supported Documentation Sources

The MCP tool currently supports:

* LangChain
* LlamaIndex
* OpenAI
* UV package manager

Example query:

```
How to publish a package with uv on GitLab
```

---

# Key Components

### MCP Server (`mcp_server.py`)

Provides a tool:

```
get_docs(query, library)
```

This tool:

* Searches documentation
* Scrapes webpages
* Cleans HTML content
* Returns structured documentation context.

---

### MCP Client (`client.py`)

The client:

* Connects to the MCP server
* Lists available tools
* Calls the `get_docs` tool
* Sends the retrieved context to the LLM.

---

### Utilities (`utils.py`)

Provides helper functions for:

* Extracting text from HTML using **trafilatura**
* Sending prompts to **OpenAI LLM**

---

# Technologies Used

* **FastMCP** – MCP server framework
* **OpenAI API** – LLM responses
* **Serper API** – Google search
* **Trafilatura** – HTML text extraction
* **HTTPX** – Async HTTP requests
* **uv** – Python dependency manager

---

# Example Workflow

1. User asks a documentation question.
2. MCP client calls the `get_docs` tool.
3. MCP server searches documentation using Serper.
4. Relevant documentation pages are scraped.
5. HTML is cleaned and converted to text.
6. The LLM generates a final answer using the retrieved context.

---

# Future Improvements

Possible enhancements:

* Parallel webpage scraping
* Caching documentation results
* Adding more documentation sources
* Embedding-based semantic search
* Integration with IDEs (Cursor / VSCode)

---

# Author
Krishna Varma Vetukuri




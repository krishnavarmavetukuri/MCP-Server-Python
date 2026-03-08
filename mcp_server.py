"""
MCP Documentation Retrieval Server

Purpose:
This MCP server exposes a tool that allows an AI agent to search official
documentation sources, scrape the content, clean it using an LLM, and return
structured context that can be used to answer developer questions.

Pipeline:
1. Search relevant documentation pages using Serper (Google Search API)
2. Fetch the raw HTML from the documentation page
3. Clean and extract useful text from HTML using an LLM
4. Return cleaned documentation text along with source links

This allows AI assistants to dynamically retrieve the latest documentation
instead of relying on outdated training data.
"""

import http.client
import json
import os
import httpx
import asyncio
from dotenv import load_dotenv
from fastmcp import FastMCP

# Utility functions for HTML cleaning and LLM interaction
from utils import clean_html_to_txt, get_response_from_llm

# Load environment variables from .env file
load_dotenv()

# Initialize MCP server instance
# "docs" is the MCP server name used by the client
mcp = FastMCP("docs")

# Serper API endpoint used to perform Google searches
SERPER_URL = "https://google.serper.dev/search"


async def search_web(query: str) -> dict | None:
    """
    Perform a web search using the Serper API.

    This function sends a query to Serper (Google search API)
    and retrieves the top search results.

    Args:
        query (str): The search query string

    Returns:
        dict | None:
            JSON response containing search results,
            typically including 'organic' results with links.
    """

    # Prepare request payload specifying query and number of results
    payload = json.dumps({"q": query, "num": 2})

    # API headers including authentication key
    headers = {
        "X-API-KEY": os.getenv("SERPER_API_KEY"),
        "Content-Type": "application/json"
    }

    # Async HTTP request for non-blocking search
    async with httpx.AsyncClient() as client:
        response = await client.post(
            SERPER_URL,
            headers=headers,
            data=payload,
            timeout=30.0
        )

        # Raise exception if request failed
        response.raise_for_status()

        return response.json()


# ---------------------------------------------------------
# Step 2: Retrieve and clean documentation page content
# ---------------------------------------------------------

async def fetch_url(url: str):
    """
    Fetch and clean documentation content from a webpage.

    This function:
    1. Downloads the raw HTML page
    2. Splits the HTML into chunks
    3. Sends each chunk to the LLM for cleaning
    4. Reconstructs cleaned text output

    Chunking is required because LLMs have token limits.

    Args:
        url (str): The documentation page URL

    Returns:
        str:
            Cleaned textual content extracted from the page
    """

    async with httpx.AsyncClient() as client:

        # Fetch raw HTML from the webpage
        response = await client.get(url, timeout=30.0)

        # Alternative fast HTML cleaner (disabled here)
        # cleaned_response = clean_html_to_txt(response.text)

        # System prompt instructing LLM to behave like a web scraper
        system_prompt = (
            "You are an AI Web scraper. Only return valid text, "
            "remove and clean every other HTML component that is not required."
        )

        # --------------------------------------------------
        # Chunk HTML to avoid exceeding LLM context limits
        # --------------------------------------------------

        chunk_size = 4000

        text_chunks = [
            response.text[i:i + chunk_size]
            for i in range(0, len(response.text), chunk_size)
        ]

        cleaned_parts = []

        # Process each HTML chunk using the LLM
        for chunk in text_chunks:

            cleaned_chunk = get_response_from_llm(
                user_prompt=chunk,
                system_prompt=system_prompt,
                model="gpt-4o-mini"
            )

            cleaned_parts.append(cleaned_chunk)

        # Combine cleaned chunks back into one document
        cleaned_response = "".join(cleaned_parts)

        return cleaned_response


# ---------------------------------------------------------
# Step 3: Supported documentation sources
# ---------------------------------------------------------

"""
Dictionary mapping supported libraries to their documentation domains.

This ensures searches are restricted to official documentation sites
using the "site:" search operator.
"""
docs_urls = {
    "langchain": "python.langchain.com/docs",
    "llama-index": "docs.llamaindex.ai/en/stable",
    "openai": "platform.openai.com/docs",
    "uv": "docs.astral.sh/uv",
}


@mcp.tool()
async def get_docs(query: str, library: str):
    """
    MCP Tool: Retrieve documentation relevant to a query.

    This tool allows an AI agent to:
    1. Search official documentation
    2. Retrieve relevant pages
    3. Clean the documentation content
    4. Return structured context with source references

    Args:
        query (str):
            The developer question or search query
            Example: "Publish a package with uv"

        library (str):
            The documentation source to search
            Supported: langchain, openai, llama-index, uv

    Returns:
        str:
            Combined cleaned documentation text
            including source links for attribution.
    """

    # Validate supported library
    if library not in docs_urls:
        raise ValueError(f"Library {library} not supported by this tool")

    # Restrict search to official documentation domain
    query = f"site:{docs_urls[library]} {query}"

    # Perform documentation search
    results = await search_web(query)

    # Handle case where no results were found
    if len(results["organic"]) == 0:
        return "No results found"

    text_parts = []

    # Process each search result
    for result in results["organic"]:

        # Extract documentation link
        link = result.get("link", "")

        # Fetch and clean page content
        raw = await fetch_url(link)

        if raw:

            # Label the source for traceability
            labeled = f"SOURCE: {link}\n{raw}"

            text_parts.append(labeled)

    # Combine results from all documentation pages
    return "\n\n".join(text_parts)


# ---------------------------------------------------------
# MCP Server Entry Point
# ---------------------------------------------------------

def main():
    """
    Start the MCP server using stdio transport.

    Stdio transport allows the MCP server to communicate
    with clients (such as Cursor, Claude Desktop, or custom
    MCP clients) via standard input/output streams.
    """

    mcp.run(transport="stdio")


# Run the MCP server when the script is executed directly
if __name__ == "__main__":
    main()
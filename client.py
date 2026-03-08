"""
MCP Client for Documentation Retrieval

Purpose:
This client connects to the MCP server, discovers available tools,
calls the documentation retrieval tool, and uses an LLM to generate
a human-readable answer based on the retrieved documentation.

Workflow:
1. Launch the MCP server using stdio transport
2. Establish a client session
3. Discover available tools exposed by the MCP server
4. Call the documentation retrieval tool
5. Pass retrieved context to an LLM for final answer generation
"""

import asyncio

# MCP client session used to communicate with the MCP server
from mcp.client.session import ClientSession

# Utility that launches a server process and connects via stdio
from mcp.client.stdio import stdio_client

# MCP configuration classes
from mcp import ClientSession, StdioServerParameters

from openai import OpenAI
import os
from dotenv import load_dotenv

# Utility function for sending prompts to the LLM
from utils import get_response_from_llm


# Load environment variables (API keys etc.)
load_dotenv()


"""
Configuration describing how to launch the MCP server.

command:
    The executable used to run the server.

args:
    Arguments passed to the command.
    In this case we use `uv run mcp_server.py`
    which runs the MCP server script inside the uv environment.

env:
    Optional environment variables for the server process.
"""
server_params = StdioServerParameters(
    command="uv",
    args=["run", "mcp_server.py"],
    env=None,
)


async def main():
    """
    Main asynchronous entry point for the MCP client.

    Steps performed:
    1. Start the MCP server process
    2. Establish communication streams
    3. Create a client session
    4. Discover available tools
    5. Call the documentation retrieval tool
    6. Generate a final answer using the LLM
    """

    # Start the MCP server and connect via stdio streams
    async with stdio_client(server_params) as (read_stream, write_stream):

        # Create a client session that communicates with the server
        async with ClientSession(read_stream, write_stream) as session:

            # Initialize the session (handshake with server)
            await session.initialize()

            # Retrieve the list of tools exposed by the MCP server
            tools_response = await session.list_tools()

            # Print available tool names for debugging or discovery
            print("Available tools:", [t.name for t in tools_response.tools])

            # ---------------------------------------------------------
            # Example developer query
            # ---------------------------------------------------------

            query = "How to use publish a package with uv on gitlab"
            library = "uv"

            """
            Call the MCP tool 'get_docs'.

            This sends a request to the MCP server which will:
            1. Search official documentation
            2. Fetch relevant pages
            3. Clean the HTML content
            4. Return structured documentation text
            """

            res = await session.call_tool(
                "get_docs",
                arguments={"query": query, "library": library}
            )

            # Extract documentation text returned from the tool
            context = res.content

            """
            Construct a prompt combining:
            - User query
            - Retrieved documentation context

            This enables retrieval-augmented generation (RAG),
            ensuring the LLM answers using fresh documentation.
            """
            user_prompt_with_context = f"Query: {query}, Context {context}"

            # ---------------------------------------------------------
            # LLM instruction prompt
            # ---------------------------------------------------------

            SYSTEM_PROMPT = """
            Answer ONLY using the provided context. If info is missing say you don't know.
            Keep every 'SOURCE:' line exactly; list sources at the end.
            """

            """
            Generate a final human-readable answer using the LLM.

            The LLM is restricted to the retrieved documentation context
            to reduce hallucinations and ensure factual answers.
            """
            answer = get_response_from_llm(
                user_prompt=user_prompt_with_context,
                system_prompt=SYSTEM_PROMPT,
                model="gpt-4o-mini"
            )

            # Print the generated answer
            print("ANSWER: ", answer)


# Run the async client when executed directly
if __name__ == "__main__":
    asyncio.run(main())
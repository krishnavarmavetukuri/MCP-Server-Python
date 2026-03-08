"""
Utility functions used across the MCP documentation retrieval system.

Responsibilities of this module:
1. Extract readable text from raw HTML pages
2. Send prompts to an LLM (OpenAI) and return the generated response

Separating these utilities into a dedicated module keeps the MCP server
logic clean and improves code reusability and maintainability.
"""

import trafilatura
import os
from dotenv import load_dotenv
from openai import OpenAI


# Load environment variables from the .env file
# This allows secure access to API keys without hardcoding them
load_dotenv()


def clean_html_to_txt(html):
    """
    Extract clean, readable text from raw HTML content.

    This function uses the `trafilatura` library which is designed for
    web scraping and article extraction. It removes navigation bars,
    scripts, styles, and other non-content HTML elements.

    Args:
        html (str):
            Raw HTML content retrieved from a webpage.

    Returns:
        str | None:
            Cleaned textual content extracted from the HTML.
            Returns None if extraction fails or no meaningful text is found.
    """

    try:
        # Extract the main textual content from HTML
        extracted = trafilatura.extract(
            html,
            include_comments=False,   # Exclude HTML comments
            include_tables=False,     # Skip tables to reduce noise
            favor_recall=False,       # Prioritize precision over recall
        )

        # Return extracted text if successful
        if extracted:
            return extracted

    except Exception as e:
        # Re-raise exception so calling functions can handle failures
        raise e


def get_response_from_llm(user_prompt, system_prompt, model="gpt-4o-mini"):
    """
    Send a prompt to an OpenAI language model and return its response.

    This function acts as a lightweight wrapper around the OpenAI
    Chat Completions API, allowing other modules to easily interact
    with the LLM without repeating client setup logic.

    Args:
        user_prompt (str):
            The main input prompt containing the task or content.

        system_prompt (str):
            Instructions that guide the behavior of the LLM.

        model (str, optional):
            OpenAI model to use for the request.
            Default: "gpt-4o-mini" (fast and cost-efficient model).

    Returns:
        str:
            The generated text response from the language model.
    """

    # Retrieve OpenAI API key from environment variables
    api_key = os.getenv("OPENAI_API_KEY")

    # Initialize OpenAI client
    openai_client = OpenAI(api_key=api_key)

    # Send chat completion request to the model
    chat_completion = openai_client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_prompt},  # Behavioral instructions
            {"role": "user", "content": user_prompt},      # Actual user input
        ],
        model=model,
    )

    # Extract and return the model's generated message
    return chat_completion.choices[0].message.content



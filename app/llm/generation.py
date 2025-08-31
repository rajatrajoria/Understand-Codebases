from typing import List, Dict
from openai import OpenAI
from app.config.settings import OPENAI_API_KEY
from app.retreival.retreiver import search
from app.retreival.retreiver import build_augmented_query

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

def generate_answer(question: str, top_k: int = 5) -> str:
    """
    Retrieves context, builds augmented query, and calls LLM for final answer.
    """

    # Step 2: Build augmented query
    augmented_query: str = build_augmented_query(question, top_k)
    # print("Augmented Query:\n", augmented_query)
    # print("Query thats going: ", augmented_query.get("augmented_query", ""))

    # Step 3: Call LLM
    response = client.chat.completions.create(
        model="gpt-4o-mini",  
        messages=[
            {"role": "system", "content": "You are an AI assistant that helps understand codebases."},
            {"role": "user", "content": augmented_query.get("augmented_query", "")}
        ],
        temperature=0.2,  # keep deterministic
        max_tokens=800
    )

    result = response.choices[0].message.content.strip()
    return result

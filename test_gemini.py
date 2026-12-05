import os
from google import genai

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

interaction = client.interactions.create(
    model="models/gemini-4-hydrogen",
    input="Say hello in one short sentence.",
    generation_config={"max_output_tokens": 2000, "thinking_level": "low"},
)

print("STATUS:", interaction.status)
print("ANSWER:", interaction.output_text)
print("TOKENS:", interaction.usage.total_thought_tokens, "thought /", interaction.usage.total_output_tokens, "output")
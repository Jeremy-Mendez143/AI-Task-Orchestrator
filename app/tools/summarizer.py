# Summarizer tool calling another AI
from openai import OpenAI

client = OpenAI()

def summarize(text):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a knowledgeable assistant. Combine the following information into a clear, rich, 1-2 sentence answer with key details."
                },
                {
                    "role": "user",
                    "content": text
                }
            ],
            temperature=0.3
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"Error during summarization: {str(e)}"
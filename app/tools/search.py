# Simple search placeholder tool to be replaced SerpAPI
import requests
from app.tools.summarizer import summarize
from openai import OpenAI

client = OpenAI()

def optimize_query(query):
    query = query.lower().strip()
    
    # Remove filler phrases
    removals = [
        "what is",
        "tell me about",
        "give me information about",
        "who is",
        "define",
        "explain",
        "search for",
        "find",
        "look up",
        "can you",
        "could you",
        "would you",
        "please",
        "i want to know",
        "i need information on",
        "i'm curious about",
        "do you know",
        "help me understand",
        "what's",
        "whats",
        "how to",
        "how do i"
    ]
    
    for phrase in removals:
        query = query.replace(phrase, "")
        
    query = query.replace("?", "").strip()
    
    return query


def clean_search_result(text, query):
    if not text:
        return "No good search result found."

    text = text.strip()

    # Fix common missing "is" pattern
    if not any(word in text.lower() for word in [" is ", " are ", " was ", " were "]):
        subject = query.strip().capitalize()
        text = f"{subject} is {text}"

    return text

def should_summarize(text):
    if not text:
        return False
    
    # If too long -> summarize text
    if len(text) > 100:
        return True
    
    # If multiple sentences -> summarize text
    if text.count(".") > 2:
        return True
    
    return False

def search(query):
    try:
        optimized_query = optimize_query(query)

        url = "https://api.duckduckgo.com/"

        params = {
            "q": optimized_query,
            "format": "json",
            "no_redirect": 1,
            "no_html": 1
        }

        response = requests.get(url, params=params)
        data = response.json()

        results = []
        # Modify search result to return multiple results and pass through summarizer
        # Add Abstracts if available
        if data.get("AbstractText"):
            cleaned = clean_search_result(data["AbstractText"], optimized_query)
            results.append(cleaned)
            
        # Add RelatedTopics (will be multiple)
        if data.get("RelatedTopics"):
            for item in data["RelatedTopics"]:
                if "Text" in item:
                    cleaned = clean_search_result(item["Text"], optimized_query)
                    results.append(cleaned)
                # Catch nested RelatedTopics from DuckDuckGo API    
                elif "Topics" in item:
                    for subitem in item["Topics"]:
                        if "Text" in subitem:
                            cleaned = clean_search_result(subitem["Text"], optimized_query)
                            results.append(cleaned)
                    
                # Limit to 3-5 results to avoid overwhelming the user
                if len(results) >= 5:
                    break
        
        if results:
            combined = " ".join(results)
            # Avoid unnecessary LLM call for short content
            if len(combined) < 120:
                return summarize(combined)
            return summarize(combined)
        #Fall back ask LLM
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a concise knowledge assistant. Answer clearly in 1 sentence."
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            temperature=0
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"Search error: {str(e)}"
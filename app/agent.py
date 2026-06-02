# Core decision making logic for the agent
from openai import OpenAI
import json
from app.utils.usage_tracker import UsageTracker
from app.utils.logger import Logger
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


class Agent:
    def __init__(self):
        self.tracker = UsageTracker()
        self.logger = Logger()
    # Helper Function to Safely Parse JSON
    def safe_parse(self, content):
        if "```" in content:
            content = content.replace("```json", "").replace("```", "").strip()

        try:
            return json.loads(content)
        except json.JSONDecodeError:
            return None
    def decide_plan(self, user_input):
        self.logger.log(f"User input: {user_input}")
        system_prompt = """
You are an AI planning engine.

Your job is to break user requests into step-by-step tool executions.

Available tools:
- calculator: math expressions
- summarizer: summarize text
- weather: get weather for a location
- search: web search for general knowledge questions

Return ONLY valid JSON in this format:

{
  "steps": [
    {
      "tool": "tool_name",
      "input": "tool_input"
    }
  ]
}

You may reference previous outputs using variables:

- $weather → last weather result
- $calculator → last calculator result
- $summarizer → last summary
- $search → last search result
- $last_result → most recent output

Context handling rules:

- If the user says:
  "that", "it", "this", "previous result"
  → You MUST use "$last_result" as input

- If a step depends on a previous step, you MUST chain using variables:
  Example:
  weather → summarizer should use "$weather"

- Always prefer using memory variables when context refers to previous results

Planning rules:

- You may output 1 or multiple steps
- Keep steps minimal but COMPLETE
- If the user asks to summarize, ALWAYS include a summarizer step
- If multiple actions are requested (e.g., "weather and summarize"), you MUST include ALL steps
- Steps should be ordered logically (dependency order)

Strict rules:

- Output ONLY valid JSON
- Do NOT include explanations
- Do NOT include markdown
- Do NOT include any extra text
"""

        attempts = 2
        for _ in range(attempts):
            self.logger.log(f"Sending request to LLM...")
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ],
                temperature=0
            )
            self.logger.log(f"LLM response received")
            
            content = response.choices[0].message.content.strip()
            parsed = self.safe_parse(content)
            
            self.logger.log(f"Raw content: {content}")
            self.logger.log(f"Parsed output: {parsed}")
            
            if parsed and isinstance(parsed, dict) and "steps"in parsed:
                self.tracker.add(response.usage)
                self.logger.log(f"Plan generated: {parsed['steps']}")
                return parsed, self.tracker
            
            self.logger.log(f"Invalid parse, retrying...")
            
        # Fallback 
        self.logger.log(f"Fallback triggered: no valid tool found")
        return {"steps": []}, self.tracker

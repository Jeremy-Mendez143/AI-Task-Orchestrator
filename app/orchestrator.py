# Routes tasks, manages flow
# Brings together agents and tools, handles task execution logic

from app.agent import Agent
from app.tools.calculator import calculate
from app.tools.summarizer import summarize
from app.tools.weather import get_weather
from app.tools.search import search
from app.memory.memory_store import Memory


class Orchestrator:
    def __init__(self):
        self.agent = Agent()
        self.memory = Memory()

        # Tool registry
        self.tools = {
            "calculator": calculate,
            "summarizer": summarize,
            "weather": get_weather,
            "search": search
        }

    def handle_task(self, user_input):
        try:
            self.agent.logger.log(f"Orchestrator received task: {user_input}")

            decision, tracker = self.agent.decide_plan(user_input)

            steps = decision.get("steps", [])
            results = []

            self.agent.logger.log(f"Plan received: {steps}")

            for step in steps:
                tool_name = step.get("tool")
                tool_input = step.get("input")
                
                # SAFE GUARD: Ensure tool_input is a string
                if tool_input is None:
                    tool_input = ""

                # SAFETY: skip invalid steps
                if not tool_name:
                    self.agent.logger.log("Skipping step with missing tool")
                    continue

                # MEMORY DEFAULT HANDLING
                tool_input = tool_input or ""
                    
                self.agent.logger.log(f"Memory before substitution: {self.memory.get_all()}")
                
                # VARIABLE SUBSTITUTION ($vars)
                memory_dict = self.memory.get_all() or {}
                
                if tool_input:
                    for key, value in memory_dict.items():
                        tool_input = tool_input.replace(f"${key}", str(value))
                    

                self.agent.logger.log(
                    f"Executing step: {tool_name} | {tool_input}"
                )

                # TOOL VALIDATION
                if tool_name not in self.tools:
                    self.agent.logger.log(f"Unknown tool in step: {tool_name}")
                    continue

                # EXECUTE TOOL
                result = self.tools[tool_name](tool_input)

                self.agent.logger.log(f"Step result: {result}")

                results.append({
                    "tool": tool_name,
                    "input": tool_input,
                    "output": result
                })

                # MEMORY UPDATE
                self.memory.save(tool_name, result)
                self.memory.save("last_result", result)
                

            stats = tracker.report()

            # OUTPUT FORMATTING (kept for debugging/logging only)
            if results:
                formatted_results = "\n".join(
                    [f"{r['tool'].upper()} -> {r['output']}" for r in results]
                )
            else:
                formatted_results = "No results generated."

            # ✅ NEW: FINAL ANSWER ONLY (hides tool chain from UI)
            final_answer = ""

            if results:
                final_answer = results[-1]["output"]
            else:
                final_answer = "No results generated."

            return {
                "input": user_input,
                "plan": steps,
                "answer": final_answer,
                "stats": stats
            }

        except Exception as e:
            self.agent.logger.log(f"ERROR: {str(e)}")
            return f"Error: {str(e)}"
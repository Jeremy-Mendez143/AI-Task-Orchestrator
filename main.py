# CLI entry point
# Pulls in central controller and starts the command loop
from app.orchestrator import Orchestrator

def main():
    orchestrator = Orchestrator()
    
    print("AI Task Orchestrator (type 'exit' to quit)\n")
    # Begin command loop until user types 'exit'
    while True:
        user_input = input("> ")
        
        if user_input.lower() == "exit":
            break
        result = orchestrator.handle_task(user_input)
        print(f"\n{result}\n")
if __name__ == "__main__":
    main()
    
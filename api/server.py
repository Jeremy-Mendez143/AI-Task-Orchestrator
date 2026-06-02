from flask import Flask, request, jsonify
from app.orchestrator import Orchestrator
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")


app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="/")

# Initialize orchestrator for memory persistence
orchestrator = Orchestrator()

@app.route("/")
def ui():
    return app.send_static_file("index.html")

@app.route("/memory", methods=["GET"])
def get_memory():
    return jsonify(orchestrator.memory.get_all())

@app.route("/run", methods=["POST"])
def run_task():
    try:
        data = request.get_json()
        
        if not data or "input" not in data:
            return jsonify({"error": "Missing 'input' field"}), 400
        
        user_input = data["input"]
        
        response = orchestrator.handle_task(user_input)
        
        return jsonify({
            "input": user_input,
            "answer": response["answer"],
            "usage": response["stats"]
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
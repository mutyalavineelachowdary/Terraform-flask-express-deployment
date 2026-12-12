from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import socket
from datetime import datetime

app = Flask(__name__)
CORS(app)

# In-memory data store for demonstration
ITEMS = [
    {"id": 1, "title": "Task 1: Single EC2 Deployment", "status": "Completed"},
    {"id": 2, "title": "Task 2: Multi-EC2 Architecture", "status": "In Progress"},
    {"id": 3, "title": "Task 3: AWS ECS & ECR Containerization", "status": "Planned"}
]

@app.route("/", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "Flask Backend API",
        "hostname": socket.gethostname(),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    })

@app.route("/api/status", methods=["GET"])
def get_status():
    return jsonify({
        "status": "online",
        "backend": "Python Flask",
        "server_host": socket.gethostname(),
        "server_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "environment": os.environ.get("FLASK_ENV", "production")
    })

@app.route("/api/items", methods=["GET", "POST"])
def handle_items():
    if request.method == "POST":
        data = request.get_json() or {}
        new_title = data.get("title", "").strip()
        if not new_title:
            return jsonify({"error": "Title is required"}), 400
        
        new_item = {
            "id": len(ITEMS) + 1,
            "title": new_title,
            "status": data.get("status", "Active")
        }
        ITEMS.append(new_item)
        return jsonify({"message": "Item added successfully", "item": new_item}), 201

    return jsonify({"count": len(ITEMS), "items": ITEMS})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return "Test server is running!"

@app.route('/generate_response', methods=['POST'])
def generate_response():
    data = request.get_json()
    user_query = data.get("text")
    return jsonify({'ai_text': f"Echo: {user_query}"})

if __name__ == "__main__":
    app.run(debug=True)

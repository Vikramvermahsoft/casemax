import json
import duckdb
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import numpy as np

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"])

# --- Database Setup ---
db = duckdb.connect("samurai_dojo.db")
db.execute("CREATE TABLE IF NOT EXISTS duel_history (player_id TEXT, move TEXT, timestamp TIMESTAMP)")

# --- Bayesian / HMC Logic ---
# Hidden States: 0 = Defensive, 1 = Aggressive, 2 = Balanced
# Observations: 'block', 'strike', 'parry'
transition_matrix = np.array([[0.7, 0.1, 0.2], [0.2, 0.6, 0.2], [0.3, 0.3, 0.4]])
emission_matrix = np.array([[0.6, 0.1, 0.3], [0.1, 0.7, 0.2], [0.3, 0.3, 0.4]])

def predict_intent(last_move_idx):
    # Simplified Bayesian update: P(State | Observation)
    # Returns the most likely hidden state (Intent)
    probs = transition_matrix[last_move_idx] * emission_matrix[:, last_move_idx]
    return np.argmax(probs / probs.sum())

# --- WebSocket Manager ---
class DojoManager:
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, player_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[player_id] = websocket

    def disconnect(self, player_id: str):
        del self.active_connections[player_id]

    async def broadcast(self, message: dict):
        for connection in self.active_connections.values():
            await connection.send_text(json.dumps(message))

manager = DojoManager()

@app.websocket("/ws/{player_id}")
async def websocket_endpoint(websocket: WebSocket, player_id: str):
    await manager.connect(player_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            move_data = json.loads(data)
            move = move_data["move"]

            # Log to DuckDB for post-game pattern analysis
            db.execute("INSERT INTO duel_history VALUES (?, ?, now())", [player_id, move])

            # Calculate HMC Prediction
            move_map = {"block": 0, "strike": 1, "parry": 2}
            predicted_intent_idx = predict_intent(move_map.get(move, 1))
            intents = ["Defensive", "Aggressive", "Balanced"]

            await manager.broadcast({
                "player": player_id,
                "move": move,
                "ai_insight": f"Steampunk Lens detects {intents[predicted_intent_idx]} intent."
            })
    except WebSocketDisconnect:
        manager.disconnect(player_id)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
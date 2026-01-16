from flask import Flask, render_template_string, jsonify, request
import json
import os

app = Flask(__name__)
DATA_PATH = os.getenv("GAME_DATA_PATH", "/app/data/game_state.json")

def init_game():
    return {"board": [[None] * 7 for _ in range(6)], "turn": "Red", "winner": None}

def load_game():
    if os.path.exists(DATA_PATH):
        try:
            with open(DATA_PATH, 'r') as f: return json.load(f)
        except: return init_game()
    return init_game()

def save_game(state):
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    with open(DATA_PATH, 'w') as f: json.dump(state, f)

def check_winner(board):
    for r in range(6):
        for c in range(4):
            if board[r][c] and board[r][c] == board[r][c+1] == board[r][c+2] == board[r][c+3]: return board[r][c]
    for r in range(3):
        for c in range(7):
            if board[r][c] and board[r][c] == board[r+1][c] == board[r+2][c] == board[r+3][c]: return board[r][c]
    for r in range(3):
        for c in range(4):
            if board[r][c] and board[r][c] == board[r+1][c+1] == board[r+2][c+2] == board[r+3][c+3]: return board[r][c]
    for r in range(3, 6):
        for c in range(4):
            if board[r][c] and board[r][c] == board[r-1][c+1] == board[r-2][c+2] == board[r-3][c+3]: return board[r][c]
    return None

@app.route('/')
def index():
    state = load_game()
    return render_template_string(HTML_TEMPLATE, **state)

@app.route('/drop/<int:col>', methods=['POST'])
def drop(col):
    state = load_game()
    if state.get('winner'): return jsonify(state)
    
    for row in reversed(range(6)):
        if state['board'][row][col] is None:
            state['board'][row][col] = state['turn']
            winner = check_winner(state['board'])
            if winner: state['winner'] = winner
            else: state['turn'] = "Yellow" if state['turn'] == "Red" else "Red"
            save_game(state)
            break
            
    return jsonify(state)

@app.route('/reset', methods=['POST'])
def reset():
    state = init_game()
    save_game(state)
    return jsonify(state)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Connect 4</title>
    <style>
        :root {
            --bg-color: #1a1a2e;
            --board-color: #0f3460;
            --cell-empty: #16213e;
            --red-player: #e94560;
            --yellow-player: #f1c40f;
            --cell-size: 80px;
        }
        body { font-family: sans-serif; text-align: center; background: var(--bg-color); color: white; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; margin: 0; }
        .status { font-size: 1.5rem; margin-bottom: 20px; height: 40px; }
        .game-area { position: relative; padding: 15px; background: var(--board-color); border-radius: 15px; display: grid; grid-template-columns: repeat(7, var(--cell-size)); gap: 10px; box-shadow: 0 20px 50px rgba(0,0,0,0.5); }
        .cell { width: var(--cell-size); height: var(--cell-size); background: var(--cell-empty); border-radius: 50%; box-shadow: inset 0 5px 10px rgba(0,0,0,0.5); cursor: pointer; position: relative; }
        .cell.Red::after { content: ''; position: absolute; inset: 0; border-radius: 50%; background: var(--red-player); animation: drop 0.4s ease-out; }
        .cell.Yellow::after { content: ''; position: absolute; inset: 0; border-radius: 50%; background: var(--yellow-player); animation: drop 0.4s ease-out; }
        .cell.new-drop::after { animation: drop 0.4s ease-out; }
        @keyframes drop { from { transform: translateY(-500px); } to { transform: translateY(0); } }
        .btn { margin-top: 30px; padding: 10px 20px; background: #e94560; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
    </style>
</head>
<body>
    <h1>4 in a Row</h1>
    <div id="status" class="status">
        {% if winner %} {{ winner }} Wins! 🎉 {% else %} Turn: {{ turn }} {% endif %}
    </div>
    
    <div class="game-area" id="board">
        {% for r in range(6) %}
            {% for c in range(7) %}
                <div class="cell {{ board[r][c] if board[r][c] }}" onclick="makeMove({{ c }})" data-row="{{ r }}" data-col="{{ c }}"></div>
            {% endfor %}
        {% endfor %}
    </div>

    <button class="btn" onclick="resetGame()">New Game</button>

    <script>
        async function makeMove(col) {
            const response = await fetch(`/drop/${col}`, { method: 'POST' });
            const state = await response.json();
            updateBoard(state);
        }

        async function resetGame() {
            const response = await fetch('/reset', { method: 'POST' });
            const state = await response.json();
            updateBoard(state);
        }

        function updateBoard(state) {
            const status = document.getElementById('status');
            if (state.winner) {
                status.innerHTML = `<span style="color: #4cd137">${state.winner} Wins! 🎉</span>`;
            } else {
                status.innerText = `Turn: ${state.turn}`;
                status.style.color = "white";
            }

            const cells = document.querySelectorAll('.cell');
            cells.forEach(cell => {
                const r = cell.getAttribute('data-row');
                const c = cell.getAttribute('data-col');
                const val = state.board[r][c];
            
                if (val && !cell.classList.contains(val)) {
                    cell.classList.add(val);
                } else if (!val) {
                    cell.classList.remove('Red', 'Yellow');
                }
            });
        }
    </script>
</body>
</html>
'''

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
# Dockerized Connect 4

A small web-based Connect 4 game built with Python and Flask, packaged as a Docker image. Two players (Red and Yellow) take turns dropping discs into a 6x7 board; the app detects horizontal, vertical and diagonal wins.

## Run with Docker

```bash
docker build -t connect4 .
docker run -p 5000:5000 connect4
```

Then open http://localhost:5000 in your browser.

To keep the game state across container restarts, mount a volume for the data directory:

```bash
docker run -p 5000:5000 -v connect4-data:/app/data connect4
```

## Run locally without Docker

```bash
pip install flask
python app.py
```

The app listens on port `5000`.

## How it works

- `app.py` — the whole application: Flask routes, game logic (board state, turn switching, winner detection) and the HTML/CSS/JS board UI.
- `Dockerfile` — builds the image from the slim `python:3.9-slim` base, installs Flask, copies the app and exposes port `5000`.
- Game state is persisted as JSON. The path defaults to `/app/data/game_state.json` and can be changed with the `GAME_DATA_PATH` environment variable.

### Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Game board UI |
| `POST` | `/drop/<col>` | Drop a disc into column `col` (0-6), returns the updated state as JSON |
| `POST` | `/reset` | Reset the board, returns the fresh state as JSON |

## What this project demonstrates

- Containerizing a Python web app with a custom Dockerfile
- Using a slim base image to keep the image small
- Persisting application state outside the container filesystem with a volume
- A small REST-style JSON API behind a browser UI

## Author

Built by **Royi Yahud** — Cloud & DevOps Infrastructure Engineer.
Portfolio: https://royiy.github.io/

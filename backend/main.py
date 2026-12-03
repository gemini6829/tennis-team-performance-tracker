import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
)

DB_PATH = Path(__file__).with_name("tracker.db")

@app.get("/players")
def get_players():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        players = conn.execute(
            "SELECT player_id, name FROM players ORDER BY name, player_id"
        ).fetchall()

    return [dict(player) for player in players]
@app.get("/players/{player_id}/ratings")

def get_player_ratings(
    player_id: int,
    rating_type: Literal["singles", "doubles"] = "singles",
):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row

        player = conn.execute(
            "SELECT player_id, name FROM players WHERE player_id = ?",
            (player_id,),
        ).fetchone()

        if player is None:
            raise HTTPException(status_code=404, detail="Player not found")

        ratings = conn.execute(
            """
            SELECT rating_date, value
            FROM ratings
            WHERE player_id = ? AND rating_type = ?
            ORDER BY rating_date ASC
            """,
            (player_id, rating_type),
        ).fetchall()

    return {
        "player": dict(player),
        "rating_type": rating_type,
        "ratings": [dict(rating) for rating in ratings],
    }
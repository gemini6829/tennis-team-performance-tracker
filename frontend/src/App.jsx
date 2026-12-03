
import { useEffect, useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const API_URL = "http://127.0.0.1:8000";

export default function App() {
  const [players, setPlayers] = useState(null);
  const [playerId, setPlayerId] = useState("");
  const [history, setHistory] = useState(null);
  const [rosterError, setRosterError] = useState("");
  const [ratingsError, setRatingsError] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    async function loadPlayers() {
      try {
        const response = await fetch(`${API_URL}/players`, {
          signal: controller.signal,
        });
        if (!response.ok) {
          throw new Error(`Could not load players (${response.status}).`);
        }

        const roster = await response.json();
        setPlayers(roster);
        if (roster.length > 0) {
          setPlayerId(String(roster[0].player_id));
        }
      } catch (error) {
        if (error.name !== "AbortError") setRosterError(error.message);
      }
    }

    loadPlayers();
    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (!playerId) return;

    const controller = new AbortController();

    async function loadRatings() {
      try {
        const response = await fetch(
          `${API_URL}/players/${playerId}/ratings`,
          { signal: controller.signal }
        );
        if (!response.ok) {
          throw new Error(`Could not load ratings (${response.status}).`);
        }

        setHistory(await response.json());
      } catch (error) {
        if (error.name !== "AbortError") setRatingsError(error.message);
      }
    }

    loadRatings();
    return () => controller.abort();
  }, [playerId]);

  if (rosterError) return <p role="alert">{rosterError}</p>;
  if (!players) return <p>Loading players…</p>;
  if (players.length === 0) return <p>No players available.</p>;

  return (
    <main className="utr-page">
      <h1>Singles UTR history</h1>
      <label htmlFor="player">Player </label>
      <select
        id="player"
        value={playerId}
        onChange={(event) => {
          setHistory(null);
          setRatingsError("");
          setPlayerId(event.target.value);
        }}
      >
        {players.map((player) => (
          <option key={player.player_id} value={player.player_id}>
            {player.name}
          </option>
        ))}
      </select>

      {ratingsError && <p role="alert">{ratingsError}</p>}
      {!ratingsError && !history && <p>Loading ratings…</p>}
      {history?.ratings.length === 0 && <p>No singles ratings available.</p>}

      {history?.ratings.length > 0 && (
        <ResponsiveContainer width="100%" height={320}>
          <LineChart data={history.ratings}>
            <XAxis dataKey="rating_date" />
            <YAxis
              domain={["dataMin - 0.1", "dataMax + 0.1"]}
              tickFormatter={(value) => value.toFixed(1)}
            />
            <Tooltip />
            <Line dataKey="value" name="UTR" stroke="#ffffff" />
          </LineChart>
        </ResponsiveContainer>
      )}
    </main>
  );
}
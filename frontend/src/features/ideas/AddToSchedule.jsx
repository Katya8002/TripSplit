import { useState } from "react";

import api from "../../api/client";

export default function AddToSchedule({ tripId, idea }) {
  const [open, setOpen] = useState(false);
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [error, setError] = useState("");
  const [done, setDone] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    try {
      await api.post(`/trips/${tripId}/schedule/`, {
        idea: idea.id,
        title: idea.title,
        location: idea.address,
        description: idea.note,
        start: new Date(start).toISOString(),
        end: new Date(end).toISOString(),
      });
      setDone(true);
      setOpen(false);
    } catch (err) {
      const data = err.response?.data;
      setError(data ? Object.values(data).flat().join(" ") : "Не вдалося додати в розклад");
    }
  }

  if (done) return <p>Додано в розклад</p>;

  return (
    <div>
      {!open && <button onClick={() => setOpen(true)}>Додати в розклад</button>}
      {open && (
        <form onSubmit={handleSubmit}>
          <input
            type="datetime-local"
            value={start}
            onChange={(event) => setStart(event.target.value)}
            required
          />
          <input
            type="datetime-local"
            value={end}
            onChange={(event) => setEnd(event.target.value)}
            required
          />
          <button type="submit">Зберегти</button>
          <button type="button" onClick={() => setOpen(false)}>
            Скасувати
          </button>
        </form>
      )}
      {error && <p>{error}</p>}
    </div>
  );
}
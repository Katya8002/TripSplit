import { useState } from "react";
import api from "../../api/client";

export default function CalendarExportButton({ tripId }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleDownload() {
    setLoading(true);
    setError("");

    try {
      const response = await api.get(
        `/trips/${tripId}/schedule/export/`,
        { responseType: "blob" }
      );

      const url = URL.createObjectURL(response.data);
      const link = document.createElement("a");

      link.href = url;
      link.download = `trip-${tripId}.ics`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      setTimeout(() => URL.revokeObjectURL(url), 30000);
    } catch {
      setError("Не вдалося завантажити календар");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <button
        type="button"
        onClick={handleDownload}
        disabled={loading}
      >
        {loading
          ? "Завантаження..."
          : "Завантажити в календар (.ics)"}
      </button>

      {error && <p>{error}</p>}
    </div>
  );
}
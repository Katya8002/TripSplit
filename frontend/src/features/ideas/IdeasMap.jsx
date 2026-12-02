import "leaflet/dist/leaflet.css";

import L from "leaflet";
import { useEffect, useState } from "react";
import {
  MapContainer,
  Marker,
  Popup,
  TileLayer,
  useMap,
  useMapEvents,
} from "react-leaflet";

import { reverseGeocode, round6, searchPlaces } from "./geocoding";

const markerIcon = L.icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

const DEFAULT_CENTER = [49.8397, 24.0297];

function ClickHandler({ onPoint }) {
  useMapEvents({
    click(event) {
      onPoint(event.latlng.lat, event.latlng.lng);
    },
  });
  return null;
}

function FlyTo({ focus }) {
  const map = useMap();
  useEffect(() => {
    if (focus) map.flyTo([focus.lat, focus.lng], Math.max(map.getZoom(), 16));
  }, [map, focus]);
  return null;
}

export default function IdeasMap({ ideas, picked, onPick }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [searching, setSearching] = useState(false);
  const [message, setMessage] = useState("");
  const [focus, setFocus] = useState(null);

  const located = ideas.filter((idea) => idea.latitude && idea.longitude);
  const center = located.length
    ? [Number(located[0].latitude), Number(located[0].longitude)]
    : DEFAULT_CENTER;

  async function handlePoint(lat, lng) {
    const roundedLat = round6(lat);
    const roundedLng = round6(lng);
    try {
      const place = await reverseGeocode(roundedLat, roundedLng);
      onPick({ ...place, lat: roundedLat, lng: roundedLng });
    } catch {
      onPick({ lat: roundedLat, lng: roundedLng, title: "", address: "" });
    }
  }

  async function handleSearch() {
    const text = query.trim();
    if (!text) return;
    setSearching(true);
    setMessage("");
    try {
      const found = await searchPlaces(text);
      setResults(found);
      if (found.length === 0) setMessage("Нічого не знайдено");
    } catch {
      setResults([]);
      setMessage("Не вдалося виконати пошук");
    } finally {
      setSearching(false);
    }
  }

  function handleChoose(place) {
    setResults([]);
    setQuery("");
    setFocus({ lat: place.lat, lng: place.lng });
    onPick(place);
  }

  function handleKeyDown(event) {
    if (event.key === "Enter") {
      event.preventDefault();
      handleSearch();
    }
  }

  return (
    <div style={{ margin: "16px 0" }}>
      <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
        <input
          style={{ flex: 1 }}
          placeholder="Пошук місця"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button type="button" onClick={handleSearch} disabled={searching}>
          {searching ? "Пошук..." : "Знайти"}
        </button>
      </div>
      {message && <p>{message}</p>}
      {results.length > 0 && (
        <ul style={{ listStyle: "none", padding: 0, margin: "0 0 8px" }}>
          {results.map((place, index) => (
            <li key={`${place.lat}-${place.lng}-${index}`}>
              <button
                type="button"
                style={{ textAlign: "left", width: "100%" }}
                onClick={() => handleChoose(place)}
              >
                {[place.title, place.address].filter(Boolean).join(", ")}
              </button>
            </li>
          ))}
        </ul>
      )}
      <div style={{ height: 320 }}>
        <MapContainer center={center} zoom={12} style={{ height: "100%" }}>
          <TileLayer
            attribution="&copy; OpenStreetMap"
            url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <ClickHandler onPoint={handlePoint} />
          <FlyTo focus={focus} />
          {located.map((idea) => (
            <Marker
              key={idea.id}
              icon={markerIcon}
              position={[Number(idea.latitude), Number(idea.longitude)]}
            >
              <Popup>{idea.title}</Popup>
            </Marker>
          ))}
          {picked && (
            <Marker icon={markerIcon} position={[picked.lat, picked.lng]}>
              <Popup>{picked.title || "Нова точка"}</Popup>
            </Marker>
          )}
        </MapContainer>
      </div>
    </div>
  );
}
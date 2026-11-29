import "leaflet/dist/leaflet.css";

import L from "leaflet";
import { MapContainer, Marker, Popup, TileLayer, useMapEvents } from "react-leaflet";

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

function ClickHandler({ onPick }) {
  useMapEvents({
    click(event) {
      onPick(event.latlng.lat, event.latlng.lng);
    },
  });
  return null;
}

export default function IdeasMap({ ideas, onPick }) {
  const located = ideas.filter((idea) => idea.latitude && idea.longitude);
  const center = located.length
    ? [Number(located[0].latitude), Number(located[0].longitude)]
    : DEFAULT_CENTER;

  return (
    <div style={{ height: 320, margin: "16px 0" }}>
      <MapContainer center={center} zoom={12} style={{ height: "100%" }}>
        <TileLayer
          attribution="&copy; OpenStreetMap"
          url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <ClickHandler onPick={onPick} />
        {located.map((idea) => (
          <Marker
            key={idea.id}
            icon={markerIcon}
            position={[Number(idea.latitude), Number(idea.longitude)]}
          >
            <Popup>{idea.title}</Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
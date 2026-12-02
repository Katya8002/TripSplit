const BASE = "https://nominatim.openstreetmap.org";

export function round6(value) {
  return Number(Number(value).toFixed(6));
}

function buildPlace(item) {
  const a = item.address || {};
  const road = a.road || a.pedestrian || a.footway || "";
  const street = [road, a.house_number].filter(Boolean).join(" ");
  const city = a.city || a.town || a.village || "";
  return {
    lat: round6(item.lat),
    lng: round6(item.lon),
    title: item.name || road || city,
    address: [street, city].filter(Boolean).join(", "),
  };
}

export async function reverseGeocode(lat, lng) {
  const url = `${BASE}/reverse?format=jsonv2&addressdetails=1&accept-language=uk&lat=${lat}&lon=${lng}`;
  const response = await fetch(url);
  if (!response.ok) throw new Error("reverse failed");
  const data = await response.json();
  if (data.error) throw new Error("not found");
  return buildPlace(data);
}

export async function searchPlaces(query) {
  const url = `${BASE}/search?format=jsonv2&addressdetails=1&limit=5&accept-language=uk&q=${encodeURIComponent(query)}`;
  const response = await fetch(url);
  if (!response.ok) throw new Error("search failed");
  const data = await response.json();
  return data.map(buildPlace);
}
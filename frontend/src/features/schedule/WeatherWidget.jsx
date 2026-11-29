import { useEffect, useState } from "react";

import api from "../../api/client";

const CODE_LABELS = {
  0: "Ясно",
  1: "Переважно ясно",
  2: "Мінлива хмарність",
  3: "Хмарно",
  45: "Туман",
  48: "Паморозь",
  51: "Легка мряка",
  53: "Мряка",
  55: "Сильна мряка",
  61: "Невеликий дощ",
  63: "Дощ",
  65: "Сильний дощ",
  71: "Невеликий сніг",
  73: "Сніг",
  75: "Сильний сніг",
  80: "Короткочасний дощ",
  81: "Зливи",
  82: "Сильні зливи",
  95: "Гроза",
};

export default function WeatherWidget({ tripId, itemId }) {
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let ignore = false;
    api
      .get(`/trips/${tripId}/schedule/${itemId}/weather/`)
      .then(({ data }) => {
        if (!ignore) setWeather(data);
      })
      .catch(() => {
        if (!ignore) setWeather({ available: false });
      })
      .finally(() => {
        if (!ignore) setLoading(false);
      });
    return () => {
      ignore = true;
    };
  }, [tripId, itemId]);

  if (loading) return <span> Погода...</span>;
  if (!weather?.available) return <span> Погода недоступна</span>;

  return (
    <span>
      {" "}
      {CODE_LABELS[weather.weather_code] || "Погода"}, {Math.round(weather.temp_min)}…
      {Math.round(weather.temp_max)}°C, опади {weather.precipitation} мм
    </span>
  );
}
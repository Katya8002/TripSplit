from datetime import UTC

from django.utils.timezone import now


def escape_text(value):
    return (
        value.replace("\\", "\\\\")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\n", "\\n")
        .replace(",", "\\,")
        .replace(";", "\\;")
    )


def format_datetime(value):
    return value.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")


def fold_line(line):
    parts = []
    current = ""
    size = 0

    for char in line:
        char_size = len(char.encode("utf-8"))

        if size + char_size > 75:
            parts.append(current)
            current = " "
            size = 1

        current += char
        size += char_size

    parts.append(current)

    return "\r\n".join(parts)


def build_calendar(trip):
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//TripSplit//Calendar//UK",
        "CALSCALE:GREGORIAN",
        f"X-WR-CALNAME:{escape_text(trip.title)}",
    ]

    timestamp = format_datetime(now())

    for item in trip.schedule_items.all():
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:schedule-{item.id}@tripsplit.local",
            f"DTSTAMP:{timestamp}",
            f"DTSTART:{format_datetime(item.start)}",
            f"SUMMARY:{escape_text(item.title)}",
            f"DESCRIPTION:{escape_text(item.description)}",
            f"LOCATION:{escape_text(item.location)}",
        ])

        if item.end > item.start:
            lines.append(f"DTEND:{format_datetime(item.end)}")

        lines.append("END:VEVENT")

    lines.append("END:VCALENDAR")

    return "\r\n".join(fold_line(line) for line in lines) + "\r\n"
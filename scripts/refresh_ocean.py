"""Run python3 scripts/refresh_ocean.py [saved GitHub contributions HTML]."""
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.request import urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/users/nihaonewworld/contributions"


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "data-date" in data and "data-level" in data:
            self.days[date.fromisoformat(data["data-date"])] = int(data["data-level"])


def render(html):
    calendar = Calendar()
    calendar.feed(html)
    days = sorted(calendar.days.items())
    if not 365 <= len(days) <= 371 or (days[-1][0] - days[0][0]).days != len(days) - 1:
        raise ValueError("Missing or incomplete GitHub calendar")
    start, end = days[0][0], days[-1][0]
    offset = (start.weekday() + 1) % 7
    grid = []
    for i, (day, level) in enumerate(days):
        week, row = divmod(i + offset, 7)
        if level not in range(5) or week >= 54:
            raise ValueError("Unexpected GitHub calendar format")
        x, y = 26 + week * 14, 68 + row * 14
        if day.day == 1 and week <= 51:
            grid.append(f'<text x="{x}" y="58">{day:%b}</text>')
        grid.append(f'<rect class="l{level}" x="{x}" y="{y}" width="11" height="11" rx="3"/>')
    active = sum(level > 0 for _, level in days)
    template = Path(__file__).with_name("ocean.svg.in").read_text()
    result = template.replace("{{grid}}", "\n".join(grid)).replace(
        "{{summary}}", f"{start:%d %b %Y} – {end:%d %b %Y}  ·  {active} active days")
    ElementTree.fromstring(result)
    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        html = Path(sys.argv[1]).read_text()
    else:
        with urlopen(URL, timeout=30) as response:
            html = response.read().decode()
    (ROOT / "assets/whale-calendar.svg").write_text(render(html))

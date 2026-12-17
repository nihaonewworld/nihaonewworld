"""Run python3 scripts/refresh_ocean.py [saved GitHub contributions HTML]."""
from base64 import b64encode
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import re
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
        x, y = 24 + week * 13.5, 70 + row * 14
        if day.day == 1 and week <= 51:
            grid.append(f'<text x="{x:g}" y="60">{day:%b}</text>')
        grid.append(f'<rect class="l{level}" x="{x:g}" y="{y}" width="11" height="11" rx="3"/>')
    active = sum(level > 0 for _, level in days)
    template = Path(__file__).with_name("ocean.svg.in").read_text()
    result = template.replace("{{grid}}", "\n".join(grid)).replace(
        "{{summary}}", f"{start:%d %b %Y} – {end:%d %b %Y}  ·  {active} active days")
    # GitHub displays an SVG as an isolated image, so embed its two layers.
    for layer in ("clouds", "whale-nap"):
        data = Path(__file__).with_name(layer + ".png").read_bytes()
        result = result.replace("{{" + layer + "}}", b64encode(data).decode("ascii"))
    ElementTree.fromstring(result)
    return result


def render_stats(html):
    calendar = Calendar()
    calendar.feed(html)
    dates = sorted(calendar.days)
    counts = [int(n.replace(",", "")) for n in
              re.findall(r">([0-9,]+) contributions? on ", html)]
    active = sum(v > 0 for v in calendar.days.values())
    if len(counts) != active:
        raise ValueError("Contribution counts do not match calendar cells")
    longest = streak = 0
    for day in dates:
        streak = streak + 1 if calendar.days[day] else 0
        longest = max(longest, streak)
    metrics = [
        ("blue", sum(counts), "Contributions"),
        ("purple", active, "Active days"),
        ("lake", longest, "Longest streak (days)"),
        ("pink", max(counts, default=0), "Most in a day"),
    ]
    cards = []
    for i, (shade, value, label) in enumerate(metrics):
        cards.append(f'<g transform="translate({i * 244} 4)">'
                     f'<rect class="{shade}" width="228" height="103" rx="15"/>'
                     f'<text class="value" x="114" y="46">{value}</text>'
                     f'<text x="114" y="79">{label}</text></g>')
    period = f'{dates[0]:%d %b %Y} – {dates[-1]:%d %b %Y}'
    template = Path(__file__).with_name("stats.svg.in").read_text()
    result = template.replace("{{cards}}", "\n".join(cards)).replace("{{range}}", period)
    ElementTree.fromstring(result)
    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        html = Path(sys.argv[1]).read_text()
    else:
        with urlopen(URL, timeout=30) as response:
            html = response.read().decode()
    ocean = render(html)
    stats = render_stats(html)
    (ROOT / "assets/whale-calendar.svg").write_text(ocean)
    (ROOT / "assets/stats.svg").write_text(stats)

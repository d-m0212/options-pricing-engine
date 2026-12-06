"""Draw a small, dependency-free SVG chart from Monte Carlo result rows."""

import math
from pathlib import Path


def save_convergence_chart(rows: list[dict], path: Path) -> None:
    """Plot estimates with 95% intervals and analytical reference lines."""
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="445" viewBox="0 0 960 445">',
        '<rect width="960" height="445" fill="#ffffff"/>',
        '<text x="480" y="29" text-anchor="middle" font-family="Arial" font-size="20" '
        'font-weight="bold" fill="#17253d">Monte Carlo convergence to Black-Scholes</text>',
        '<text x="480" y="49" text-anchor="middle" font-family="Arial" font-size="12" '
        'fill="#516178">Dots: simulated prices | Bars: approximate 95% intervals | Dashed: analytical price</text>',
    ]

    for option, left, color in (("call", 82, "#087e8b"), ("put", 552, "#ad4e00")):
        points = [row for row in rows if row["option"] == option]
        x0, x1, y0, y1 = left, left + 345, 85, 345
        target = points[0]["analytic_price"]
        low = min([target] + [row["ci_lower"] for row in points])
        high = max([target] + [row["ci_upper"] for row in points])
        padding = max((high - low) * 0.12, 0.1)
        low -= padding
        high += padding
        log_min = math.log10(points[0]["draws"])
        log_max = math.log10(points[-1]["draws"])

        def x_pos(draws: int) -> float:
            return x0 + (math.log10(draws) - log_min) / (log_max - log_min) * (x1 - x0)

        def y_pos(value: float) -> float:
            return y1 - (value - low) / (high - low) * (y1 - y0)

        parts.append(f'<text x="{(x0 + x1) / 2:.1f}" y="77" text-anchor="middle" '
                     f'font-family="Arial" font-size="16" font-weight="bold" fill="{color}">'
                     f'{option.title()} price ($ per unit)</text>')
        for tick in range(5):
            value = low + (high - low) * tick / 4
            y = y_pos(value)
            parts.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" '
                         'stroke="#e6ebf1"/>')
            parts.append(f'<text x="{x0 - 8}" y="{y + 4:.1f}" text-anchor="end" '
                         'font-family="Arial" font-size="11" fill="#516178">{value:.2f}</text>')
        parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#67758b"/>')
        parts.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="#67758b"/>')
        parts.append(f'<line x1="{x0}" y1="{y_pos(target):.1f}" x2="{x1}" '
                     f'y2="{y_pos(target):.1f}" stroke="#25334a" stroke-width="2" '
                     'stroke-dasharray="6,4"/>')
        coordinates = " ".join(f'{x_pos(row["draws"]):.1f},{y_pos(row["estimate"]):.1f}'
                               for row in points)
        parts.append(f'<polyline points="{coordinates}" fill="none" stroke="{color}" '
                     'stroke-width="2"/>')
        for row in points:
            x = x_pos(row["draws"])
            center = y_pos(row["estimate"])
            top = y_pos(row["ci_upper"])
            bottom = y_pos(row["ci_lower"])
            parts.append(f'<line x1="{x:.1f}" y1="{top:.1f}" x2="{x:.1f}" '
                         f'y2="{bottom:.1f}" stroke="{color}" stroke-width="2"/>')
            for end in (top, bottom):
                parts.append(f'<line x1="{x - 5:.1f}" y1="{end:.1f}" x2="{x + 5:.1f}" '
                             f'y2="{end:.1f}" stroke="{color}" stroke-width="2"/>')
            parts.append(f'<circle cx="{x:.1f}" cy="{center:.1f}" r="4" fill="{color}"/>')
            parts.append(f'<text x="{x:.1f}" y="{y1 + 18}" text-anchor="middle" '
                         f'font-family="Arial" font-size="11" fill="#516178">'
                         f'{row["draws"]:,}</text>')
        parts.append(f'<text x="{(x0 + x1) / 2:.1f}" y="{y1 + 43}" text-anchor="middle" '
                     'font-family="Arial" font-size="12" fill="#34435a">Simulated outcomes (log scale)</text>')

    parts.append('<text x="480" y="425" text-anchor="middle" font-family="Arial" '
                 'font-size="12" fill="#516178">One seeded run; intervals reflect sampling error '
                 'under the assumed model, not market-price uncertainty.</text>')
    parts.append('</svg>')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts), encoding="utf-8")

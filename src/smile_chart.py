"""Draw the illustrative implied-volatility smile as a standalone SVG."""

from pathlib import Path


def save_smile_chart(rows: list[dict], output_file: Path) -> None:
    """Plot recovered volatility against strike, with explicit synthetic labeling."""
    ordered = sorted(rows, key=lambda row: row["strike"])
    left, right, top, bottom = 100.0, 690.0, 80.0, 350.0
    x_min, x_max = ordered[0]["strike"], ordered[-1]["strike"]
    values = [row["implied_volatility"] * 100 for row in ordered]
    low, high = min(values) - 2, max(values) + 2

    def x_pos(strike: float) -> float:
        return left + (strike - x_min) / (x_max - x_min) * (right - left)

    def y_pos(percent: float) -> float:
        return bottom - (percent - low) / (high - low) * (bottom - top)

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="790" height="445" viewBox="0 0 790 445">',
        '<rect width="790" height="445" fill="white"/>',
        '<text x="395" y="30" text-anchor="middle" font-family="Arial" font-size="21" '
        'font-weight="bold" fill="#17253d">Illustrative implied-volatility smile</text>',
        '<text x="395" y="51" text-anchor="middle" font-family="Arial" font-size="12" '
        'fill="#516178">Synthetic call prices, one expiry; this is not observed market data</text>',
    ]
    for tick in range(5):
        percent = low + (high - low) * tick / 4
        y = y_pos(percent)
        parts.append(f'<line x1="{left:.1f}" y1="{y:.1f}" x2="{right:.1f}" y2="{y:.1f}" '
                     'stroke="#e6ebf1"/>')
        parts.append(f'<text x="{left - 10:.1f}" y="{y + 4:.1f}" text-anchor="end" '
                     f'font-family="Arial" font-size="12" fill="#516178">{percent:.1f}%</text>')
    parts.append(f'<line x1="{left:.1f}" y1="{top:.1f}" x2="{left:.1f}" '
                 f'y2="{bottom:.1f}" stroke="#67758b"/>')
    parts.append(f'<line x1="{left:.1f}" y1="{bottom:.1f}" x2="{right:.1f}" '
                 f'y2="{bottom:.1f}" stroke="#67758b"/>')

    spot = ordered[0]["stock_price"]
    if x_min <= spot <= x_max:
        x = x_pos(spot)
        parts.append(f'<line x1="{x:.1f}" y1="{top:.1f}" x2="{x:.1f}" '
                     f'y2="{bottom:.1f}" stroke="#9caac0" stroke-dasharray="5,5"/>')
        parts.append(f'<text x="{x + 7:.1f}" y="{top + 13:.1f}" font-family="Arial" '
                     f'font-size="11" fill="#516178">Spot ${spot:.0f}</text>')

    coordinates = " ".join(f'{x_pos(row["strike"]):.1f},{y_pos(row["implied_volatility"] * 100):.1f}'
                           for row in ordered)
    parts.append(f'<polyline points="{coordinates}" fill="none" stroke="#087e8b" '
                 'stroke-width="3"/>')
    for row in ordered:
        x = x_pos(row["strike"])
        y = y_pos(row["implied_volatility"] * 100)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#087e8b"/>')
        parts.append(f'<text x="{x:.1f}" y="{bottom + 20:.1f}" text-anchor="middle" '
                     f'font-family="Arial" font-size="12" fill="#34435a">${row["strike"]:.0f}</text>')
    parts.extend([
        '<text x="395" y="405" text-anchor="middle" font-family="Arial" '
        'font-size="13" fill="#34435a">Strike price ($)</text>',
        '<text x="20" y="215" transform="rotate(-90 20 215)" text-anchor="middle" '
        'font-family="Arial" font-size="13" fill="#34435a">Annual implied volatility (%)</text>',
        '</svg>',
    ])
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(parts), encoding="utf-8")

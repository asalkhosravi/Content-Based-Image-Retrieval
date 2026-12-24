"""Grouped bar chart with no extra plotting dependencies."""


def draw(rows, path):
    colors = ("#1759a6", "#008578")
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" '
           'viewBox="0 0 960 540" font-family="Segoe UI, sans-serif" fill="#172f47">',
           '<rect width="100%" height="100%" fill="white"/>',
           '<text x="40" y="50" font-size="26" font-weight="bold">Image retrieval by method</text>']
    for i, label in enumerate(("Precision@10", "mAP")):
        x = 650 + 165 * i
        svg.append(f'<rect x="{x}" y="35" width="16" height="16" fill="{colors[i]}"/>')
        svg.append(f'<text x="{x+24}" y="49">{label}</text>')
    for percent in range(0, 101, 20):
        y = 460 - 3.5 * percent
        svg.append(f'<path d="M85 {y} H930" stroke="#d4dfe8"/>')
        svg.append(f'<text x="72" y="{y+5}" text-anchor="end">{percent}%</text>')
    for i, (name, precision, ap) in enumerate(rows):
        center = 170 + i * 169
        svg.append(f'<text x="{center}" y="496" text-anchor="middle" font-weight="bold">{name}</text>')
        for offset, value, color in zip((-35, 35), (precision, ap), colors):
            x = center + offset
            h = 350 * value
            svg.append(f'<rect x="{x-28}" y="{460-h}" width="56" height="{h}" fill="{color}"/>')
            svg.append(f'<text x="{x}" y="{450-h}" text-anchor="middle">{value:.1%}</text>')
    path.write_text("\n".join(svg + ["</svg>"]), encoding="utf-8")

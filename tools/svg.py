from html import escape
ink = "#142c3a"
teal = "#00645d"
line = "#32706b"

def text(x, y, value, size=17, anchor="middle", color=ink, weight=500):
    return (
        f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" fill="{color}" '
        f'font-size="{size}" font-weight="{weight}">{escape(value)}</text>'
    )

def path(d, color=ink, width=2.1):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'

def rect(x, y, w, h, fill, stroke="none", radius=3):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'

def h(a, b, y):
    assert a <= b
    return path(f"M{a:g} {y:g}H{b:g}")

def node(x, y):
    return f'<circle cx="{x:g}" cy="{y:g}" r="3.2" fill="{ink}"/>'

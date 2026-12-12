"""LD networks with series contacts, parallel paths and IEC blocks."""
from .svg import escape, h, line, node, path, rect, teal, text

def contact(x, y, token):
    operator = next((op for op in (">=", "<=", "<>", "=", "<", ">")
                     if token.startswith(op)), None)
    if operator:
        variable, value = token[len(operator):].split()
        radius = max(33, 6 * (len(operator) + len(value) + 2))
        return [
            rect(x-radius, y-12, 2*radius, 24, "#eef5f5", line),
            text(x, y+5, f"{operator} {value}", 14, color=teal, weight=700),
            text(x, y-19, variable, 15),
        ], radius
    negated = token.startswith("!")
    result = [
        path(f"M{x-9:g} {y-10:g}V{y+10:g} M{x+9:g} {y-10:g}V{y+10:g}"),
        text(x, y-19, token.removeprefix("!"), 14 if len(token.removeprefix("!")) > 7 else 16),
    ]
    if negated:
        result.append(path(f"M{x-12:g} {y+13:g}L{x+12:g} {y-13:g}", color=teal))
    return result, 9


def width(items):
    return sum(max(104, 28 + 12 * len(name)) for name in items)


def segment(items, start, end, y):
    extra = (end - start - width(items)) / max(1, len(items))
    if extra < 0:
        raise ValueError("Shorten labels or split the network")
    cursor = start
    shapes = []
    for name in items:
        span = width([name]) + extra
        x = start + span / 2
        symbol, radius = contact(x, y, name)
        shapes.extend([h(cursor, x-radius, y), *symbol])
        cursor = x + radius
        start += span
    return shapes + [h(cursor, end, y)]

def coil(x, y, name, mode):
    return [
        h(x-28, x-15, y),
        path(f"M{x-7:g} {y-11:g} Q{x-22:g} {y:g} {x-7:g} {y+11:g} M{x+7:g} {y-11:g} Q{x+22:g} {y:g} {x+7:g} {y+11:g}"),
        h(x+15, x+28, y),
        text(x, y-19, name, 16, weight=700),
        *([text(x, y+5, mode, 13, color=teal, weight=700)] if mode else []),
    ]

def draw_network(number, rung, y, right):
    pre = rung.get("pre", [])
    branches = rung.get("branches", [])
    block = rung.get("block")
    shapes = [rect(13, y-17, 43, 24, "#eaf5f2"),
              text(34, y, f"N{number}", 13, color=teal, weight=700)]
    # Keep the coil label clear of both the last contact and the right rail.
    output = rung.get("coil", "")
    padding = max(70, len(output)*8 + 15)
    x = right - padding
    end = x - padding
    if block:
        if branches or output:
            raise ValueError("Use a separate coil network before a block")
        if block in ("TON", "CTU"):
            args = ["IN = rung", "PT", "Q"] if block == "TON" else ["CU = rung", "R", "PV", "CV", "Q"]
            title = f"{block} · {rung['instance']}"
        elif block in ("ADD", "MOVE"):
            args = ["IN1", "IN2", "OUT"] if block == "ADD" else ["IN", "OUT"]
            title = block
        else:
            raise ValueError(f"Unknown block {block}")
        labels = [a if "=" in a else f"{a} = {rung[a]}" for a in args]
        box = max(240, 13 * max(map(len, [title, *labels])) + 32)
        left = right - box - 36
        shapes.extend(segment(pre, 65, left, y))
        shapes.extend([rect(left, y-35, box, 39+22*len(labels), "#eef5f5", line),
                       text(left+box/2, y-13, title, 17, color=teal, weight=700),
                       h(right-36, right, y)])
        for i, label in enumerate(labels):
            shapes.append(text(left+box/2, y+10+22*i, label, 15))
        return shapes, y+22*len(labels)+4

    if not output or any(not row for row in branches):
        raise ValueError("Provide a coil and nonempty parallel paths")
    bottom = y
    if branches:
        left = 65 + max(42, width(pre))
        stop = end - 32
        bottom += 62 * (len(branches)-1)
        shapes.extend(segment(pre, 65, left, y))
        shapes.extend([path(f"M{left} {y}V{bottom} M{stop} {y}V{bottom}"),
                       node(left, y), node(stop, y), h(stop, end, y)])
        for index, row in enumerate(branches):
            shapes.extend(segment(row, left, stop, y+62*index))
    else:
        shapes.extend(segment(pre, 65, end, y))
    shapes.extend([h(end, x-28, y), *coil(x, y, output, rung.get("mode")), h(x+28, right, y)])
    return shapes, bottom


def render(tag, networks):
    if not networks:
        raise ValueError("At least one network required")
    right = 721
    for rung in networks:
        allowed = {"pre", "branches", "coil", "mode", "block", "instance",
                   "PT", "Q", "R", "PV", "CV", "IN", "OUT", "IN1", "IN2"}
        if not isinstance(rung, dict) or set(rung) - allowed:
            raise ValueError(f"Invalid network or unsupported field: {rung}")
        branches = rung.get("branches", [])
        if not isinstance(branches, list) or rung.get("mode", "") not in ("", "S", "R"):
            raise ValueError("Invalid branches or coil mode")
        for row in [rung.get("pre", []), *branches]:
            if not isinstance(row, list) or not all(isinstance(v, str) and v.strip("! ") for v in row):
                raise ValueError("Each contact path must be an array of signal names")
        pre = width(rung.get("pre", []))
        branch = max((width(row) for row in rung.get("branches", [])), default=0)
        allowance = 2*max(70, len(rung.get("coil", ""))*8 + 15)
        if "block" in rung:
            allowance = max(300, 13*max(len(str(v)) for v in rung.values())+200)
        right = max(right, 65 + max(pre, 42) + branch + 32 + allowance)
    y = 82
    elements = []
    for number, rung in enumerate(networks, 1):
        shapes, lowest = draw_network(number, rung, y, right)
        elements.extend(shapes)
        y = lowest + 72
    height = y - 36
    title = f"LD {tag} · 래더 회로"
    result = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {right+39} {height}" role="img" aria-labelledby="title" font-family="Noto Sans CJK KR, sans-serif">',
        f'<title id="title">{escape(title)}</title>',
        rect(1,1,right+37,height-2,"#fff","#b8d3d0",10),
        text(24,29,title,16,"start",teal,700),
        path(f"M65 42 V{height-13} M{right} 42 V{height-13}",line,2.7),
        *elements, "</svg>",
    ]
    return "\n  ".join(result) + "\n"

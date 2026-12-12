"""Draw a scan table or binary timing chart."""
from .svg import escape, ink, teal, path, rect, text


def render(kind, title, columns, rows, note=""):
    if not rows or not columns or any(len(values) != len(columns) for _, values in rows):
        raise ValueError("Nonempty columns and matching row lengths required")
    if kind == "table":
        return panel(title, columns, rows, note)
    if kind != "timing" or any(v not in (0, 1) for _, values in rows for v in values):
        raise ValueError("Use table or timing with binary samples")
    return timing(title, columns, rows, note)


def timing(title, labels, rows, note):
    count=len(labels)
    edge_start, edge_end = 170, 728
    dx = (edge_end-edge_start)/count
    bottom=62+len(rows)*46
    series = []
    for i, label_value in enumerate(labels):
        x=edge_start + dx*i
        series.extend([
            path(f"M{x:g} 53V{bottom:g}","#cfdddf",1),
            text(x+dx/2,53,str(label_value),13,color="#415964"),
        ])
    series.append(path(f"M{edge_end} 53V{bottom}","#cfdddf",1))
    for i,(label_value, values) in enumerate(rows):
        baseline=93+i*46
        signal_color = [teal,"#73509d","#ad4e16","#245079"][i%4]
        series.append(text(20,baseline-8,label_value,16,"start",ink,700))
        command=f"M{edge_start:g} {baseline-22*values[0]:g}"
        for step,value in enumerate(values):
            if step>0 and value!=values[step-1]:
                command += f"V{baseline-22*value:g}"
            command += f"H{edge_start+dx*(step+1):g}"
        series.append(path(command,signal_color,3))
    height=bottom+41
    graphic=[
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" role="img" aria-labelledby="title" font-family="Noto Sans CJK KR, sans-serif">',
        f'<title id="title">{escape(title)}</title>',
        rect(1,1,758,height-2,"#fff","#b8d3d0",10),
        text(20,28,title,18,"start",teal,700),
        *series,text(20,height-14,note,14,"start",teal),"</svg>",
    ]
    return "\n  ".join(graphic)+"\n"

def panel(title,columns,rows,note):
    x0,x1=177,734
    width=(x1-x0)/len(columns)
    bottom=78+38*len(rows)
    height=bottom+46
    shapes=[rect(1,1,758,height-2,"#fff","#b8d3d0",10),text(20,29,title,18,"start",teal,700)]
    for i,col in enumerate(columns):
        x=x0+i*width+width/2
        shapes.append(text(x,63,str(col),14,color="#415964",weight=700))
    for i,(label,values) in enumerate(rows):
        y=76+38*i
        shapes.append(text(21,y+20,label,16,"start",teal,700))
        for j,value in enumerate(values):
            x=x0+j*width
            shapes.extend([
                rect(x+1,y,width-4,29,"#eaf5f2" if i%2==0 else "#f2f5f6","none",4),
                text(x+(width-2)/2,y+20,str(value),16),
            ])
    shapes.append(text(20,height-14,note,14,"start","#415964"))
    return "\n  ".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" role="img" aria-labelledby="title" font-family="Noto Sans CJK KR, sans-serif">',
        f'<title id="title">{escape(title)}</title>',*shapes,"</svg>"])+"\n"

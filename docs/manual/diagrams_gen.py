import html
FONT = "Inter, DejaVu Sans, sans-serif"
Y_FILL, Y_STROKE = "#FDE3A7", "#E3A92B"
G_FILL, G_STROKE = "#CFE6BC", "#6FA34B"
INK = "#2B2B2B"

def esc(s): return html.escape(s)

def text_lines(x, y, lines, size=15, weight=400, anchor="middle", fill=INK, lh=1.25):
    n = len(lines)
    y0 = y - (n - 1) * size * lh / 2 + size * 0.35
    out = []
    for i, ln in enumerate(lines):
        w = weight
        if isinstance(ln, tuple):
            ln, w = ln
        out.append(f'<text x="{x}" y="{y0 + i*size*lh:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" fill="{fill}">{esc(ln)}</text>')
    return "\n".join(out)

def rbox(x, y, w, h, lines, kind="y", size=15):
    f, s = (Y_FILL, Y_STROKE) if kind == "y" else (G_FILL, G_STROKE)
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{f}" stroke="{s}" stroke-width="1.6"/>' + text_lines(x + w/2, y + h/2, lines, size)

def diamond(cx, cy, w, h, lines, size=14):
    pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
    return f'<polygon points="{pts}" fill="{Y_FILL}" stroke="{Y_STROKE}" stroke-width="1.6"/>' + text_lines(cx, cy, lines, size)

def line(points, arrow=True, dash=False, width=1.8, color=INK):
    d = "M" + " L".join(f"{x},{y}" for x, y in points)
    extra = ' stroke-dasharray="5,4"' if dash else ""
    m = ' marker-end="url(#ah)"' if arrow else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{extra}{m}/>'

def label(x, y, s, anchor="start", size=13, weight=600):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{INK}">{esc(s)}</text>'

def svg(w, h, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>
<rect width="100%" height="100%" fill="#FFFFFF"/>
{body}
</svg>'''

# ---------------- FSM overview ----------------
def fsm():
    W = 900
    phases = [
        ("Phase A", "Update ground", "groups DB", ["For each ground group: update situational", "awareness (SA) and tasking. While doing SA", "it also adds contacts to the ISR DB."]),
        ("Phase B", "Update ISR DB", None, ["Cleans the ISR DB of expired info and", "of contacts that no longer exist."]),
        ("Phase C", "Update drones", "DB", ["Same as Phase A, but only for drones."]),
        ("Phase D", "Fire missions", "to artillery", ["For each artillery group: check contacts", "in range and assign fire missions on", "the available targets."]),
        ("Phase E", "Initiative", "attacks", ["For each fighting group: look for weaker", "enemy groups suitable to be engaged."]),
        ("Phase F", "Air support", "requests", ["For each air support request: check the", "limits, choose base, helicopter and", "loadout, spawn the helicopters."]),
    ]
    b = []
    top = 150; step = 125; bh = 76; bx = 95; bw = 190; dx = 395; dw = 400
    H = top + step * len(phases) + 40
    # panels
    b.append(f'<rect x="40" y="{top-40}" width="290" height="{H-top+10}" fill="#E6E6E6"/>')
    b.append(f'<rect x="330" y="{top-40}" width="{W-370}" height="{H-top+10}" fill="#C9C9C9"/>')
    b.append(f'<text transform="translate(62,{(top-40+H-30)/2}) rotate(-90)" font-family="{FONT}" font-size="15" font-weight="700" text-anchor="middle" fill="{INK}">1st level FSM loop (iterating phases)</text>')
    b.append(f'<text transform="translate({W-62},{(top-40+H-30)/2}) rotate(90)" font-family="{FONT}" font-size="15" font-weight="700" text-anchor="middle" fill="{INK}">2nd level FSM loop (iterating DB elements)</text>')
    # init
    b.append(rbox(bx, 20, bw, 70, [("Initialization", 600), "(do script trigger)"], "g"))
    b.append(rbox(dx, 20, dw, 70, ["Populate DBs, create mounted infantry,", "set the events handler"]))
    b.append(line([(bx+bw, 55), (dx-4, 55)], dash=True))
    b.append(line([(bx+bw/2, 90), (bx+bw/2, top-4)]))
    for i, (p, l1, l2, desc) in enumerate(phases):
        y = top + i*step
        lines = [(p, 700), l1] + ([l2] if l2 else [])
        b.append(rbox(bx, y, bw, bh, lines, size=15))
        dh = max(bh, 22*len(desc) + 22)
        dy = y + bh/2 - dh/2
        b.append(rbox(dx, dy, dw, dh, desc, size=14.5))
        cy = y + bh/2
        b.append(line([(bx+bw, cy-10), (dx-4, cy-10)], dash=True))
        # return dashed loop from the description back to the phase
        b.append(line([(dx+dw, cy), (dx+dw+18, cy), (dx+dw+18, dy+dh+14), (bx+bw+28, dy+dh+14), (bx+bw+28, cy+12), (bx+bw+4, cy+12)], dash=True, width=1.5))
        if i < len(phases)-1:
            b.append(line([(bx+bw/2, y+bh), (bx+bw/2, y+step-4)]))
    # loop back F -> A
    yF = top + (len(phases)-1)*step + bh/2
    yA = top + bh/2
    b.append(line([(bx, yF), (bx-18, yF), (bx-18, yA), (bx-4, yA)], width=2.4))
    return svg(W, H, "\n".join(b))

# ---------------- generic flowchart (phases D, E, F) ----------------
def flow(start, nodes, end, back_label_default="No"):
    """nodes: list of ('d', lines, exit_label, main_label) or ('p', lines)"""
    W = 620; cx = 250; railR = 560; railL = 60
    y = 30; b = []; exits = []
    sh = 56
    b.append(rbox(cx-120, y, 240, sh, start))
    start_mid = y + sh/2
    y += sh
    for n in nodes:
        y += 34
        if n[0] == 'd':
            dh = 84; dw = 260
            b.append(line([(cx, y-34), (cx, y-4)]))
            b.append(diamond(cx, y+dh/2, dw, dh, n[1]))
            ey = y + dh/2
            exits.append(ey)
            b.append(line([(cx+dw/2, ey), (railR, ey)], arrow=False))
            b.append(label(cx+dw/2+10, ey-8, n[2]))
            if n[3]:
                b.append(label(cx+10, y+dh+22, n[3]))
            y += dh
        else:
            ph = 56
            b.append(line([(cx, y-34), (cx, y-4)]))
            b.append(rbox(cx-120, y, 240, ph, n[1]))
            y += ph
    y += 34
    b.append(line([(cx, y-34), (cx, y-4)]))
    eh = 56
    b.append(rbox(cx-120, y, 240, eh, end, "g"))
    endy = y + eh/2
    # right rail back to start
    top_exit = min(exits)
    b.append(line([(railR, max(exits)), (railR, start_mid), (cx+124, start_mid)], width=1.6))
    # left rail from end back to start
    b.append(line([(cx-120, endy), (railL, endy), (railL, start_mid), (cx-124, start_mid)], width=2.4))
    H = y + eh + 30
    return svg(W, H, "\n".join(b))

def phaseD():
    return flow(["Checking next", "group ID"], [
        ('d', ["Already", "tasked?"], "Yes", "No"),
        ('d', ["AI", "allowed?"], "No", "Yes"),
        ('d', ["Is it", "artillery?"], "No", "Yes"),
        ('p', ["Target", "evaluation"]),
        ('d', ["Target", "found?"], "No", "Yes"),
        ('d', ["Rounds", "> 0?"], "No", "Yes"),
    ], ["Plan fire", "mission"])

def phaseE():
    return flow(["Checking next", "group ID"], [
        ('d', ["Already", "tasked?"], "Yes", "No"),
        ('d', ["AI", "allowed?"], "No", "Yes"),
        ('d', ["Fighting group?", "MBT ATGM IFV APC"], "No", "Yes"),
        ('p', ["Look for a", "weaker enemy"]),
        ('d', ["Target", "found?"], "No", "Yes"),
        ('d', ["Distance", "within limits?"], "No", "Yes"),
    ], ["Plan initiative", "movement"])

def phaseF():
    return flow(["Checking next", "air support request"], [
        ('d', ["Older than 5 min", "or group dead?"], "Yes: dropped", "No"),
        ('d', ["Cooldown or max", "missions reached?"], "Yes: waits", "No"),
        ('p', ["Search bases", "5 to 60 km away"]),
        ('d', ["Base with 2 helicopters", "and 2 free spots?"], "No: dropped", "Yes"),
        ('p', ["Choose helicopter", "type and loadout"]),
    ], ["Spawn 2 attack", "helicopters"])

# ---------------- Mission Editor trigger steps ----------------
def trigger():
    W, H = 900, 430
    b = []
    def badge(x, y, n, col):
        return f'<circle cx="{x}" cy="{y}" r="15" fill="{col}"/>' + label(x, y+5, str(n), "middle", 15, 700).replace(f'fill="{INK}"', 'fill="#FFFFFF"')
    b.append(f'<rect x="20" y="20" width="{W-40}" height="{H-40}" rx="10" fill="#F4F6F8" stroke="#9AA5B1" stroke-width="1.5"/>')
    b.append(f'<rect x="20" y="20" width="{W-40}" height="44" rx="10" fill="#DDE3EA"/>')
    b.append(label(48, 48, "Mission Editor: TRIGGERS window", "start", 16, 700))
    b.append(badge(W-60, 42, 2, "#C0392B"))
    cols = [
        ("TRIGGERS", "1 ONCE (Trigger, NO EVENT)", [("TYPE", "1 ONCE"), ("EVENT", "NO EVENT")], 3, "#D4A017"),
        ("CONDITIONS", "TIME MORE (3)", [("TYPE", "TIME MORE"), ("SECONDS", "3")], 4, "#5B7DB1"),
        ("ACTIONS", "DO SCRIPT FILE (AIEN.lua)", [("ACTION", "DO SCRIPT FILE"), ("FILE", "AIEN.lua")], 5, "#4E9A4E"),
    ]
    cw = 262; gap = 22; x0 = 40
    for i, (title, item, fields, n, col) in enumerate(cols):
        x = x0 + i*(cw+gap)
        b.append(label(x+4, 96, title, "start", 14, 700))
        b.append(f'<rect x="{x}" y="108" width="{cw}" height="120" fill="#FFFFFF" stroke="#B8C2CC"/>')
        b.append(f'<rect x="{x+6}" y="116" width="{cw-12}" height="30" rx="4" fill="#FFFFFF" stroke="{col}" stroke-width="2.2"/>')
        b.append(label(x+16, 136, item, "start", 13, 600))
        b.append(f'<rect x="{x}" y="248" width="{cw}" height="{len(fields)*42+18}" fill="#FFFFFF" stroke="{col}" stroke-width="2.2" rx="6"/>')
        for j, (k, v) in enumerate(fields):
            yy = 278 + j*42
            b.append(label(x+14, yy, k + ":", "start", 13, 600))
            b.append(f'<rect x="{x+110}" y="{yy-19}" width="{cw-124}" height="28" rx="4" fill="#F4F6F8" stroke="#B8C2CC"/>')
            b.append(label(x+120, yy, v, "start", 13, 500))
        b.append(badge(x+cw-18, 96-5, n, col))
        b.append(badge(x+cw-18, 248+len(fields)*42+18-2, n, col))
    b.append(label(W/2, H-36, "Numbers match the steps of the list above.", "middle", 13, 500))
    return svg(W, H, "\n".join(b))

for name, f in [("fsm", fsm), ("phaseD", phaseD), ("phaseE", phaseE), ("phaseF", phaseF), ("trigger", trigger)]:
    open(f"/tmp/man/img/{name}.svg", "w").write(f())
print("ok")

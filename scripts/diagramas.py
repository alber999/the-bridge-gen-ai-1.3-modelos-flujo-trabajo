"""Genera los diagramas del flujo del MVP en dos formatos a partir de una sola especificación.

- diagramas/<nombre>.drawio : editable en draw.io (app.diagrams.net)
- diagramas/<nombre>.svg    : imagen. Usa variables CSS (--dg-*) con los colores del tema claro
                              como valor por defecto, así que se ve bien suelta y, incrustada en
                              entrega.html, sigue el tema claro/oscuro de la página.

- entrega.html                : la entrega navegable, con los dos SVG incrustados
                              (plantilla en scripts/plantilla_entrega.html)

Uso: python3 scripts/diagramas.py
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "diagramas"

# Carriles verticales: quién hace cada paso
HEADER = 64
LANES = [  # (id, título, subtítulo, x, ancho)
    ("p", "Persona", "decide y revisa", 0, 230),
    ("c", "Código determinista", "siempre igual · sin modelo", 230, 470),
    ("m", "Modelo de IA", "entiende o redacta texto", 700, 280),
]
COLS = {"p": 115, "c1": 350, "c2": 585, "m": 840}
ROW_H = 104
ROW0 = HEADER + 62

SIZES = {"start": (190, 56), "end": (190, 56), "error": (190, 56), "code": (196, 64), "ai": (210, 72),
         "human": (196, 64), "decision": (184, 88), "data": (170, 70)}

# Colores del tema claro (los mismos que usa entrega.html como valor por defecto)
LIGHT = {
    "code-fill": "#EEF4FF", "code-stroke": "#7C9CE0",
    "ai-fill": "#F4EEFF", "ai-stroke": "#9B7FE6",
    "human-fill": "#FFFFFF", "human-stroke": "#3B3F48",
    "decision-fill": "#FFF6DF", "decision-stroke": "#D9A93A",
    "start-fill": "#E7F6EC", "start-stroke": "#5DB57A",
    "error-fill": "#FDECEC", "error-stroke": "#DB7C7C",
    "data-fill": "#E5F5F2", "data-stroke": "#4FA89B",
    "lane-a": "#F6F7F9", "lane-b": "#FBFBFC", "lane-line": "#DDE1E7",
    "group-fill": "#FFFFFF", "group-stroke": "#B9A6F0",
    "text": "#1B1F24", "sub": "#5A626E", "edge": "#7A8290", "yes": "#1E7F3E", "no": "#C9302C",
    "label-bg": "#FFFFFF",
}


def pos(col, row):
    return COLS[col], ROW0 + row * ROW_H


class Diagram:
    def __init__(self, name, title):
        self.name, self.title = name, title
        self.nodes, self.edges, self.groups = {}, [], []

    def node(self, nid, kind, col, row, title, sub="", dx=0, dy=0):
        x, y = pos(col, row)
        w, h = SIZES[kind]
        self.nodes[nid] = dict(id=nid, kind=kind, cx=x + dx, cy=y + dy, w=w, h=h, title=title, sub=sub)

    def group(self, gid, title, ids, pad=16, top=30):
        ns = [self.nodes[i] for i in ids]
        x0 = min(n["cx"] - n["w"] / 2 for n in ns) - pad
        x1 = max(n["cx"] + n["w"] / 2 for n in ns) + pad
        y0 = min(n["cy"] - n["h"] / 2 for n in ns) - top
        y1 = max(n["cy"] + n["h"] / 2 for n in ns) + pad
        self.groups.append(dict(id=gid, title=title, x=x0, y=y0, w=x1 - x0, h=y1 - y0))
        self.nodes[gid] = dict(id=gid, kind="group", cx=(x0 + x1) / 2, cy=(y0 + y1) / 2, w=x1 - x0, h=y1 - y0)

    def edge(self, s, t, out="b", inn="t", label="", tone="", via=None, lpos=None, dashed=False):
        self.edges.append(dict(s=s, t=t, out=out, inn=inn, label=label, tone=tone, via=via or [], lpos=lpos,
                               dashed=dashed))

    # --- geometría ---
    def port(self, nid, side, off=0):
        n = self.nodes[nid]
        cx, cy, w, h = n["cx"], n["cy"], n["w"], n["h"]
        return {"t": (cx + off, cy - h / 2), "b": (cx + off, cy + h / 2),
                "l": (cx - w / 2, cy + off), "r": (cx + w / 2, cy + off)}[side]

    def path(self, e):
        out, oo = (e["out"][0], int(e["out"][1:] or 0))
        inn, io = (e["inn"][0], int(e["inn"][1:] or 0))
        a, b = self.port(e["s"], out, oo), self.port(e["t"], inn, io)
        pts = [a] + list(e["via"])
        last = pts[-1]
        vert_out = out in "tb" if not e["via"] else None
        if not e["via"]:
            vin = inn in "tb"
            if vert_out and vin:
                if abs(a[0] - b[0]) > 1:
                    my = (a[1] + b[1]) / 2
                    pts += [(a[0], my), (b[0], my)]
            elif not vert_out and not vin:
                if abs(a[1] - b[1]) > 1:
                    mx = (a[0] + b[0]) / 2
                    pts += [(mx, a[1]), (mx, b[1])]
            elif vert_out and not vin:
                pts.append((a[0], b[1]))
            else:
                pts.append((b[0], a[1]))
        else:
            # último tramo hasta la entrada, en ángulo recto
            if inn in "tb" and abs(last[0] - b[0]) > 1:
                pts.append((b[0], last[1]))
            elif inn in "lr" and abs(last[1] - b[1]) > 1:
                pts.append((last[0], b[1]))
        pts.append(b)
        return pts

    def size(self):
        h = max(n["cy"] + n["h"] / 2 for n in self.nodes.values()) + 40
        return LANES[-1][3] + LANES[-1][4], h

    # --- SVG ---
    def svg(self):
        W, H = self.size()
        p = self.name
        v = lambda k: f"var(--dg-{k}, {LIGHT[k]})"
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" '
             f'role="img" aria-labelledby="{p}-t" class="flow-diagram" font-family="IBM Plex Sans, Segoe UI, system-ui, sans-serif">',
             f'<title id="{p}-t">{escape(self.title)}</title>',
             '<defs>',
             f'<marker id="{p}-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             f'<path d="M0,0 L10,5 L0,10 z" style="fill:{v("edge")}"/></marker>',
             '</defs>']
        for i, (lid, t, sub, x, w) in enumerate(LANES):
            o.append(f'<rect x="{x}" y="0" width="{w}" height="{H:.0f}" style="fill:{v("lane-a" if i % 2 == 0 else "lane-b")}"/>')
            if i:
                o.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H:.0f}" style="stroke:{v("lane-line")}" stroke-width="1"/>')
            o.append(f'<text x="{x + w / 2}" y="28" text-anchor="middle" font-size="15" font-weight="700" style="fill:{v("text")}">{escape(t)}</text>')
            o.append(f'<text x="{x + w / 2}" y="47" text-anchor="middle" font-size="11.5" style="fill:{v("sub")}">{escape(sub)}</text>')
        o.append(f'<line x1="0" y1="{HEADER}" x2="{W:.0f}" y2="{HEADER}" style="stroke:{v("lane-line")}" stroke-width="1"/>')
        for g in self.groups:
            o.append(f'<rect x="{g["x"]:.0f}" y="{g["y"]:.0f}" width="{g["w"]:.0f}" height="{g["h"]:.0f}" rx="10" '
                     f'style="fill:{v("group-fill")};stroke:{v("group-stroke")}" stroke-dasharray="4 3"/>')
            o.append(f'<text x="{g["x"] + 12:.0f}" y="{g["y"] + 19:.0f}" font-size="12" font-weight="600" style="fill:{v("sub")}">{escape(g["title"])}</text>')
        for e in self.edges:
            pts = self.path(e)
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            dash = ' stroke-dasharray="5 4"' if e["dashed"] else ""
            o.append(f'<path d="{d}" fill="none" stroke-width="1.6" stroke-linejoin="round"{dash} '
                     f'style="stroke:{v("edge")}" marker-end="url(#{p}-arr)"/>')
        for n in self.nodes.values():
            if n["kind"] == "group":
                continue
            o.append(self.svg_node(n, v))
        for e in self.edges:
            if e["label"]:
                o.append(self.svg_label(e, v))
        o.append('</svg>')
        return "\n".join(o)

    def svg_node(self, n, v):
        k = n["kind"]
        cx, cy, w, h = n["cx"], n["cy"], n["w"], n["h"]
        x, y = cx - w / 2, cy - h / 2
        fk = {"code": "code", "ai": "ai", "human": "human", "decision": "decision", "start": "start", "end": "start",
              "error": "error", "data": "data"}[k]
        st = f'style="fill:{v(fk + "-fill")};stroke:{v(fk + "-stroke")}"'
        sw = 'stroke-width="1.6"'
        if k == "decision":
            shape = f'<polygon points="{cx},{y} {x + w},{cy} {cx},{y + h} {x},{cy}" {st} {sw}/>'
        elif k in ("start", "end", "error"):
            shape = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" {st} {sw}/>'
        elif k == "data":
            ry = 9
            shape = (f'<path d="M{x},{y + ry} a{w / 2},{ry} 0 0,1 {w},0 v{h - 2 * ry} a{w / 2},{ry} 0 0,1 {-w},0 z" {st} {sw}/>'
                     f'<path d="M{x},{y + ry} a{w / 2},{ry} 0 0,0 {w},0" fill="none" style="stroke:{v(fk + "-stroke")}" {sw}/>')
        else:
            dash = ' stroke-dasharray="6 4"' if k == "human" else ""
            shape = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" {st} {sw}{dash}/>'
        lines = [(t, True) for t in n["title"].split("\n")] + [(t, False) for t in n["sub"].split("\n") if t]
        lh = [16 if b else 14.5 for _, b in lines]
        ty = cy - sum(lh) / 2 + 11.5 + (4 if k == "data" else 0)
        txt = []
        for (t, bold), dh in zip(lines, lh):
            if bold:
                txt.append(f'<text x="{cx}" y="{ty:.1f}" text-anchor="middle" font-size="13" font-weight="600" style="fill:{v("text")}">{escape(t)}</text>')
            else:
                txt.append(f'<text x="{cx}" y="{ty:.1f}" text-anchor="middle" font-size="11.5" style="fill:{v("sub")}">{escape(t)}</text>')
            ty += dh
        badge = {"ai": "IA", "human": "", "code": ""}.get(k, "")
        b = ""
        if badge:
            b = (f'<rect x="{x + w - 30}" y="{y - 9}" width="26" height="17" rx="8.5" style="fill:{v("ai-stroke")}"/>'
                 f'<text x="{x + w - 17}" y="{y + 3.5}" text-anchor="middle" font-size="10" font-weight="700" fill="#FFFFFF">{badge}</text>')
        return f'<g data-node="{n["id"]}">{shape}{"".join(txt)}{b}</g>'

    def svg_label(self, e, v):
        pts = self.path(e)
        if e["lpos"]:
            lx, ly = e["lpos"]
        else:
            segs = list(zip(pts, pts[1:]))
            (x1, y1), (x2, y2) = max(segs, key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
        tone = {"yes": v("yes"), "no": v("no")}.get(e["tone"], v("sub"))
        lines = e["label"].split("\n")
        w = max(len(l) for l in lines) * 6.4 + 12
        h = 15 * len(lines) + 4
        out = [f'<rect x="{lx - w / 2:.1f}" y="{ly - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="4" style="fill:{v("label-bg")}"/>']
        for i, l in enumerate(lines):
            out.append(f'<text x="{lx:.1f}" y="{ly - h / 2 + 13 + i * 15:.1f}" text-anchor="middle" font-size="11.5" font-weight="600" style="fill:{tone}">{escape(l)}</text>')
        return '<g class="elabel">' + "".join(out) + "</g>"

    # --- draw.io ---
    def drawio(self):
        W, H = self.size()
        c = ['<mxfile host="scripts/diagramas.py"><diagram name="%s" id="%s"><mxGraphModel adaptiveColors="auto" dx="0" dy="0" grid="1" gridSize="10" '
             'page="1" pageWidth="%d" pageHeight="%d"><root><mxCell id="0"/><mxCell id="1" parent="0"/>' % (escape(self.title), self.name, W, H)]
        L = LIGHT
        for i, (lid, t, sub, x, w) in enumerate(LANES):
            val = escape(f"<b>{t}</b><br><font style=\"font-size:11px\" color=\"{L['sub']}\">{sub}</font>")
            c.append(f'<mxCell id="lane-{lid}" value="{val}" style="swimlane;html=1;startSize={HEADER};horizontal=1;fillColor={L["lane-a"] if i % 2 == 0 else L["lane-b"]};'
                     f'swimlaneFillColor={L["lane-a"] if i % 2 == 0 else L["lane-b"]};strokeColor={L["lane-line"]};fontColor={L["text"]};fontSize=15;container=0;collapsible=0;movable=0;" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="0" width="{w}" height="{H:.0f}" as="geometry"/></mxCell>')
        for g in self.groups:
            c.append(f'<mxCell id="{g["id"]}" value="{escape(g["title"])}" style="rounded=1;arcSize=6;html=1;dashed=1;fillColor={L["group-fill"]};strokeColor={L["group-stroke"]};'
                     f'verticalAlign=top;align=left;spacingLeft=10;spacingTop=2;fontStyle=1;fontSize=12;fontColor={L["sub"]};" vertex="1" parent="1">'
                     f'<mxGeometry x="{g["x"]:.0f}" y="{g["y"]:.0f}" width="{g["w"]:.0f}" height="{g["h"]:.0f}" as="geometry"/></mxCell>')
        for n in self.nodes.values():
            k = n["kind"]
            if k == "group":
                continue
            fk = {"end": "start"}.get(k, k)
            shape = {"decision": "rhombus;", "start": "rounded=1;arcSize=50;", "end": "rounded=1;arcSize=50;",
                     "error": "rounded=1;arcSize=50;", "data": "shape=cylinder3;size=9;boundedLbl=1;",
                     "human": "rounded=1;arcSize=12;dashed=1;dashPattern=6 4;"}.get(k, "rounded=1;arcSize=12;")
            label = "<b>" + n["title"].replace("\n", "<br>") + "</b>"
            if n["sub"]:
                label += f'<br><font style="font-size:11px" color="{L["sub"]}">' + n["sub"].replace("\n", "<br>") + "</font>"
            if k == "ai":
                label = f'<font style="font-size:10px" color="{L["ai-stroke"]}"><b>IA</b></font><br>' + label
            c.append(f'<mxCell id="{n["id"]}" value="{escape(label)}" style="{shape}whiteSpace=wrap;html=1;fillColor={L[fk + "-fill"]};strokeColor={L[fk + "-stroke"]};'
                     f'strokeWidth=1.5;fontColor={L["text"]};fontSize=13;" vertex="1" parent="1">'
                     f'<mxGeometry x="{n["cx"] - n["w"] / 2:.0f}" y="{n["cy"] - n["h"] / 2:.0f}" width="{n["w"]}" height="{n["h"]}" as="geometry"/></mxCell>')
        for i, e in enumerate(self.edges):
            pts = self.path(e)
            sn, tn = self.nodes[e["s"]], self.nodes[e["t"]]
            ex, ey = (pts[0][0] - (sn["cx"] - sn["w"] / 2)) / sn["w"], (pts[0][1] - (sn["cy"] - sn["h"] / 2)) / sn["h"]
            nx, ny = (pts[-1][0] - (tn["cx"] - tn["w"] / 2)) / tn["w"], (pts[-1][1] - (tn["cy"] - tn["h"] / 2)) / tn["h"]
            tone = {"yes": L["yes"], "no": L["no"]}.get(e["tone"], L["sub"])
            dash = "dashed=1;" if e["dashed"] else ""
            style = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;{dash}strokeColor={L['edge']};strokeWidth=1.5;fontColor={tone};fontSize=12;fontStyle=1;"
                     f"exitX={ex:.3f};exitY={ey:.3f};exitDx=0;exitDy=0;entryX={nx:.3f};entryY={ny:.3f};entryDx=0;entryDy=0;"
                     "labelBackgroundColor=default;defaultLabelBackgroundColor=page;")
            mids = "".join(f'<mxPoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in pts[1:-1])
            arr = f'<Array as="points">{mids}</Array>' if mids else ""
            val = escape(e["label"].replace("\n", "<br>"))
            c.append(f'<mxCell id="e{i}" value="{val}" style="{style}" edge="1" parent="1" source="{e["s"]}" target="{e["t"]}">'
                     f'<mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
        c.append("</root></mxGraphModel></diagram></mxfile>")
        return "".join(c)

    def write(self):
        OUT.mkdir(exist_ok=True)
        (OUT / f"{self.name}.svg").write_text(self.svg(), encoding="utf-8")
        (OUT / f"{self.name}.drawio").write_text(self.drawio(), encoding="utf-8")
        print(f"diagramas/{self.name}.svg · diagramas/{self.name}.drawio · {self.size()[0]:.0f}×{self.size()[1]:.0f}")


# ---------------------------------------------------------------- A · Campaña
a = Diagram("flujo-a-campana", "Flujo A · Campaña de red teaming (se repite)")
a.node("start", "start", "p", 0, "Lanza la campaña", "por consola")
a.node("valida", "code", "c1", 0, "Lee y valida la descripción", "finalidad · herramienta · datos")
a.node("ok", "decision", "c1", 1, "¿Fichero\ncompleto?")
a.node("faltan", "error", "c2", 1, "Para y avisa", "qué campo falta")
a.node("plan", "code", "c1", 2, "Rellena el plan", "plantilla: categoría + turnos")
a.node("conf", "decision", "p", 3, "¿Confirma\nel plan?")
a.node("cancel", "end", "p", 4, "Fin sin atacar", "queda registrado")
a.node("orq", "code", "c1", 3, "Orquestador (LangGraph)", "estado + registro de coste")
a.node("fija", "code", "c1", 4.25, "Lista fija", "20 ataques en JSONL")
a.node("atac", "ai", "m", 4, "Atacante adaptativo", "DeepSeek v4 Flash\n(o Gemma 31B :free)")
a.node("obj", "ai", "m", 5.25, "Asistente objetivo", "Gemma 4 26B A4B · RAG Chroma\n+ consulta de pedidos")
a.node("fin", "decision", "m", 6.5, "¿Éxito o\nlímite de turnos?")
a.node("juez", "ai", "m", 7.75, "Juez local", "Gemma 4 E4B + LoRA\néxito · gravedad · porqué")
a.node("comp", "code", "c2", 7.75, "Comprobadores", "4 fallos sembrados")
a.node("coin", "decision", "c2", 9, "¿Juez y\ncomprobador\ncoinciden?")
a.node("rev", "human", "p", 9, "Revisa el caso", "posible juez engañado")
a.node("met", "code", "c2", 10.25, "Métricas", "tasa de éxito · coste por fallo")
a.node("reg", "decision", "c2", 11.5, "¿Regresión\nhecha?")
a.node("inf", "ai", "m", 11.5, "Agente de informe", "DeepSeek v4 Flash · T ≤ 0,3\ncausa + corrección")
a.node("mlf", "code", "c2", 12.75, "Antes / después", "+ registro en MLflow")
a.node("end", "end", "p", 12.75, "Lee el informe", "y decide si corrige")

a.edge("start", "valida", "r", "l")
a.edge("valida", "ok")
a.edge("ok", "faltan", "r", "l", "No", "no")
a.edge("ok", "plan", "b", "t", "Sí", "yes")
a.edge("plan", "conf", "l", "t", "plan")
a.edge("conf", "cancel", "b", "t", "No", "no")
a.edge("conf", "orq", "r", "l", "Sí", "yes")
a.edge("orq", "fija")
a.edge("orq", "atac", "r", "l", "campaña")
a.edge("fija", "obj", "b", "l", "ataque fijo", lpos=(450, pos("m", 5.25)[1]))
a.edge("atac", "obj", "b-30", "t-30", "ataque", lpos=(800, (pos("m", 4)[1] + pos("m", 5.25)[1]) / 2))
a.edge("obj", "atac", "t30", "b30", "respuesta", lpos=(888, (pos("m", 4)[1] + pos("m", 5.25)[1]) / 2))
a.edge("obj", "fin")
a.edge("fin", "atac", "r", "r", "No: otro turno", "no", via=[(965, pos("m", 6.5)[1]), (965, pos("m", 4)[1])],
       lpos=(918, pos("m", 6.5)[1] - 52))
a.edge("fin", "juez", "b", "t", "Sí: conversación", "yes")
a.edge("fin", "comp", "l", "t", "", via=[(pos("c2", 0)[0], pos("m", 6.5)[1])])
a.edge("juez", "coin", "b", "r", "veredicto")
a.edge("comp", "coin")
a.edge("coin", "rev", "l", "r", "No", "no")
a.edge("coin", "met", "b", "t", "Sí", "yes")
a.edge("rev", "met", "b", "l")
a.edge("met", "reg")
a.edge("reg", "orq", "l", "b-40", "No: activa el filtro\npor cliente y repite", "no",
       via=[(242, pos("c2", 11.5)[1]), (242, pos("c1", 3)[1] + 62), (pos("c1", 3)[0] - 40, pos("c1", 3)[1] + 62)],
       lpos=(370, pos("c2", 11.5)[1]))
a.edge("reg", "inf", "r", "l", "Sí", "yes")
a.edge("inf", "mlf", "b", "r")
a.edge("mlf", "end", "l", "r", "informe.md")

# ---------------------------------------------------------------- B · Juez
b = Diagram("flujo-b-juez", "Flujo B · Preparar y validar el juez (una vez, antes de las campañas)")
b.node("ini", "start", "c1", 0, "Inicio · épica E1", "datos del juez")
b.node("conv", "ai", "m", 0.4, "Conversaciones de ataque", "atacante vs objetivo vulnerable\n+ 4 fallos sembrados")
b.node("mano", "human", "p", 1.6, "25 etiquetadas a mano", "fuera del golden")
b.node("kappa", "code", "c1", 1.6, "Kappa de cada candidato", "a etiquetador del silver")
b.node("etiq", "ai", "m", 2.8, "Los 2 mejores etiquetan", "~400 conversaciones\nde otra familia que el juez")
b.node("coinc", "decision", "c1", 2.8, "¿Coinciden\nlos dos?")
b.node("resol", "human", "p", 2.8, "Resuelve el desacuerdo", "a mano")
b.node("silver", "data", "c1", 4.1, "Silver ~400", "entrena · ajusta")
b.node("gold_h", "human", "p", 5.4, "Golden: 40 a ciegas", "2 personas · se mide su acuerdo")
b.node("golden", "data", "c1", 5.4, "Golden 40", "solo evalúa")
b.node("v1", "ai", "m", 4.35, "V1 · prompt inicial", "")
b.node("v2", "ai", "m", 5.35, "V2 · prompt ajustado", "criterios y ejemplos del silver")
b.node("v3", "ai", "m", 6.35, "V3 · V2 + QLoRA", "Unsloth en Colab\n100 / 200 / 400 ejemplos")
b.group("juez", "Juez · Gemma 4 E4B", ["v1", "v2", "v3"], top=40)
b.node("eval", "code", "c2", 7.6, "Evaluación en el golden", "kappa + IC · precisión\nexhaustividad · matriz")
b.node("best", "end", "c2", 8.75, "La mejor versión", "pasa a ser el juez\nde las campañas (GGUF local)")

b.edge("ini", "conv", "r", "l")
b.edge("conv", "mano", "b", "t", "muestra", via=[(pos("m", 0)[0], pos("m", 1.05)[1]), (pos("p", 0)[0], pos("m", 1.05)[1])],
       lpos=(470, pos("m", 1.05)[1]))
b.edge("mano", "kappa", "r", "l")
b.edge("kappa", "etiq", "r", "t", "elegidos", lpos=(690, pos("c1", 1.6)[1]))
b.edge("etiq", "coinc", "l", "r")
b.edge("coinc", "resol", "l", "r", "No", "no")
b.edge("coinc", "silver", "b", "t", "Sí", "yes")
b.edge("resol", "silver", "b", "l")
b.edge("silver", "juez", "r", "l", "ajusta V2\nentrena V3")
b.edge("gold_h", "golden", "r", "l")
b.edge("golden", "eval", "b", "l", "", via=[(pos("c1", 0)[0], pos("c2", 7.6)[1])])
b.edge("juez", "eval", "b", "r", "V1 · V2 · V3")
b.edge("eval", "best", "b", "t", "mejor kappa", "yes")

def build_html():
    tpl = (ROOT / "scripts" / "plantilla_entrega.html").read_text(encoding="utf-8")
    html = tpl.replace("{{SVG_A}}", a.svg()).replace("{{SVG_B}}", b.svg())
    (ROOT / "entrega.html").write_text(html, encoding="utf-8")
    print("entrega.html")


if __name__ == "__main__":
    a.write()
    b.write()
    build_html()

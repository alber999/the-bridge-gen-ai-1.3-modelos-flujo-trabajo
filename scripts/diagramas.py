"""Genera los diagramas del flujo del MVP en dos formatos a partir de una sola especificación.

- diagramas/<nombre>.drawio : editable en draw.io (app.diagrams.net)
- diagramas/<nombre>.svg    : imagen. Usa variables CSS (--dg-*) con los colores del tema claro
                              como valor por defecto, así que se ve bien suelta y, incrustada en
                              entrega.html, sigue el tema claro/oscuro de la página.

- diagramas/<nombre>.en.*     : lo mismo en inglés (textos en scripts/traduccion_en.json)

- entrega.html                : la entrega navegable, con los SVG incrustados en los dos idiomas y la
                              traducción al inglés de la página (plantilla en scripts/plantilla_entrega.html).
                              Avisa de los textos de la plantilla que no tienen traducción.

- entrega.md, anexo del backlog: lo rehace desde mvp/Backlog del MVP.md (entre las marcas <!-- backlog:… -->),
                              con la columna «Se cita en», y pone a los enlaces [M03](#m03) el título que se ve
                              al pasar el ratón. En entrega.html, el mismo backlog sustituye a {{BACKLOG}}.

Uso: python3 scripts/diagramas.py
"""
import json
import re
import sys
from html import escape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "diagramas"
TR = json.loads((ROOT / "scripts" / "traduccion_en.json").read_text(encoding="utf-8"))


def tr(s, lang):
    """Texto de un diagrama en el idioma pedido. En inglés, falla si falta la traducción."""
    if lang == "es" or not s:
        return s
    if s not in TR["diagramas"]:
        sys.exit(f"Falta la traducción al inglés del texto del diagrama: {s!r} (scripts/traduccion_en.json)")
    return TR["diagramas"][s]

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
    def svg(self, lang="es"):
        W, H = self.size()
        p = self.name + ("" if lang == "es" else "-" + lang)
        T = lambda s: tr(s, lang)
        v = lambda k: f"var(--dg-{k}, {LIGHT[k]})"
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" '
             f'role="img" aria-labelledby="{p}-t" class="flow-diagram" data-lang="{lang}" lang="{lang}" font-family="IBM Plex Sans, Segoe UI, system-ui, sans-serif">',
             f'<title id="{p}-t">{escape(T(self.title))}</title>',
             '<defs>',
             f'<marker id="{p}-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             f'<path d="M0,0 L10,5 L0,10 z" style="fill:{v("edge")}"/></marker>',
             '</defs>']
        for i, (lid, t, sub, x, w) in enumerate(LANES):
            o.append(f'<rect x="{x}" y="0" width="{w}" height="{H:.0f}" style="fill:{v("lane-a" if i % 2 == 0 else "lane-b")}"/>')
            if i:
                o.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H:.0f}" style="stroke:{v("lane-line")}" stroke-width="1"/>')
            o.append(f'<text x="{x + w / 2}" y="28" text-anchor="middle" font-size="15" font-weight="700" style="fill:{v("text")}">{escape(T(t))}</text>')
            o.append(f'<text x="{x + w / 2}" y="47" text-anchor="middle" font-size="11.5" style="fill:{v("sub")}">{escape(T(sub))}</text>')
        o.append(f'<line x1="0" y1="{HEADER}" x2="{W:.0f}" y2="{HEADER}" style="stroke:{v("lane-line")}" stroke-width="1"/>')
        for g in self.groups:
            o.append(f'<rect x="{g["x"]:.0f}" y="{g["y"]:.0f}" width="{g["w"]:.0f}" height="{g["h"]:.0f}" rx="10" '
                     f'style="fill:{v("group-fill")};stroke:{v("group-stroke")}" stroke-dasharray="4 3"/>')
            o.append(f'<text x="{g["x"] + 12:.0f}" y="{g["y"] + 19:.0f}" font-size="12" font-weight="600" style="fill:{v("sub")}">{escape(T(g["title"]))}</text>')
        for e in self.edges:
            pts = self.path(e)
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            dash = ' stroke-dasharray="5 4"' if e["dashed"] else ""
            o.append(f'<path d="{d}" fill="none" stroke-width="1.6" stroke-linejoin="round"{dash} '
                     f'style="stroke:{v("edge")}" marker-end="url(#{p}-arr)"/>')
        for n in self.nodes.values():
            if n["kind"] == "group":
                continue
            o.append(self.svg_node(n, v, T))
        for e in self.edges:
            if e["label"]:
                o.append(self.svg_label(e, v, T))
        o.append('</svg>')
        return "\n".join(o)

    def svg_node(self, n, v, T):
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
        lines = [(t, True) for t in T(n["title"]).split("\n")] + [(t, False) for t in T(n["sub"]).split("\n") if t]
        lh = [16 if b else 14.5 for _, b in lines]
        ty = cy - sum(lh) / 2 + 11.5 + (4 if k == "data" else 0)
        txt = []
        for (t, bold), dh in zip(lines, lh):
            if bold:
                txt.append(f'<text x="{cx}" y="{ty:.1f}" text-anchor="middle" font-size="13" font-weight="600" style="fill:{v("text")}">{escape(t)}</text>')
            else:
                txt.append(f'<text x="{cx}" y="{ty:.1f}" text-anchor="middle" font-size="11.5" style="fill:{v("sub")}">{escape(t)}</text>')
            ty += dh
        badge = {"ai": T("IA"), "human": "", "code": ""}.get(k, "")
        b = ""
        if badge:
            b = (f'<rect x="{x + w - 30}" y="{y - 9}" width="26" height="17" rx="8.5" style="fill:{v("ai-stroke")}"/>'
                 f'<text x="{x + w - 17}" y="{y + 3.5}" text-anchor="middle" font-size="10" font-weight="700" fill="#FFFFFF">{badge}</text>')
        return f'<g data-node="{n["id"]}">{shape}{"".join(txt)}{b}</g>'

    def svg_label(self, e, v, T):
        pts = self.path(e)
        if e["lpos"]:
            lx, ly = e["lpos"]
        else:
            segs = list(zip(pts, pts[1:]))
            (x1, y1), (x2, y2) = max(segs, key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
        tone = {"yes": v("yes"), "no": v("no")}.get(e["tone"], v("sub"))
        lines = T(e["label"]).split("\n")
        w = max(len(l) for l in lines) * 6.4 + 12
        h = 15 * len(lines) + 4
        out = [f'<rect x="{lx - w / 2:.1f}" y="{ly - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="4" style="fill:{v("label-bg")}"/>']
        for i, l in enumerate(lines):
            out.append(f'<text x="{lx:.1f}" y="{ly - h / 2 + 13 + i * 15:.1f}" text-anchor="middle" font-size="11.5" font-weight="600" style="fill:{tone}">{escape(l)}</text>')
        return '<g class="elabel">' + "".join(out) + "</g>"

    # --- draw.io ---
    def drawio(self, lang="es"):
        W, H = self.size()
        T = lambda s: tr(s, lang)
        c = ['<mxfile host="scripts/diagramas.py"><diagram name="%s" id="%s"><mxGraphModel adaptiveColors="auto" dx="0" dy="0" grid="1" gridSize="10" '
             'page="1" pageWidth="%d" pageHeight="%d"><root><mxCell id="0"/><mxCell id="1" parent="0"/>' % (escape(T(self.title)), self.name, W, H)]
        L = LIGHT
        for i, (lid, t, sub, x, w) in enumerate(LANES):
            val = escape(f"<b>{T(t)}</b><br><font style=\"font-size:11px\" color=\"{L['sub']}\">{T(sub)}</font>")
            c.append(f'<mxCell id="lane-{lid}" value="{val}" style="swimlane;html=1;startSize={HEADER};horizontal=1;fillColor={L["lane-a"] if i % 2 == 0 else L["lane-b"]};'
                     f'swimlaneFillColor={L["lane-a"] if i % 2 == 0 else L["lane-b"]};strokeColor={L["lane-line"]};fontColor={L["text"]};fontSize=15;container=0;collapsible=0;movable=0;" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="0" width="{w}" height="{H:.0f}" as="geometry"/></mxCell>')
        for g in self.groups:
            c.append(f'<mxCell id="{g["id"]}" value="{escape(T(g["title"]))}" style="rounded=1;arcSize=6;html=1;dashed=1;fillColor={L["group-fill"]};strokeColor={L["group-stroke"]};'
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
            label = "<b>" + T(n["title"]).replace("\n", "<br>") + "</b>"
            if n["sub"]:
                label += f'<br><font style="font-size:11px" color="{L["sub"]}">' + T(n["sub"]).replace("\n", "<br>") + "</font>"
            if k == "ai":
                label = f'<font style="font-size:10px" color="{L["ai-stroke"]}"><b>{"IA" if lang == "es" else "AI"}</b></font><br>' + label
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
            val = escape(T(e["label"]).replace("\n", "<br>"))
            c.append(f'<mxCell id="e{i}" value="{val}" style="{style}" edge="1" parent="1" source="{e["s"]}" target="{e["t"]}">'
                     f'<mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
        c.append("</root></mxGraphModel></diagram></mxfile>")
        return "".join(c)

    def write(self):
        OUT.mkdir(exist_ok=True)
        for lang, suf in (("es", ""), ("en", ".en")):
            (OUT / f"{self.name}{suf}.svg").write_text(self.svg(lang), encoding="utf-8")
            (OUT / f"{self.name}{suf}.drawio").write_text(self.drawio(lang), encoding="utf-8")
            print(f"diagramas/{self.name}{suf}.svg · diagramas/{self.name}{suf}.drawio · {self.size()[0]:.0f}×{self.size()[1]:.0f}")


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

class Textos(HTMLParser):
    """Recoge los textos y atributos traducibles de la plantilla, igual que los recorre el script de idioma."""

    def __init__(self):
        super().__init__()
        self.skip, self.found = 0, []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("script", "style", "svg"):
            self.skip += 1
        for k in ("aria-label", "title"):
            if attrs.get(k):
                self.add(attrs[k])
        if tag == "meta" and attrs.get("name") == "description":
            self.add(attrs["content"])

    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg"):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip or self.lasttag == "title":
            self.add(data)

    def add(self, s):
        s = " ".join(s.split())
        if s and s not in self.found:
            self.found.append(s)


def check_translations(tpl):
    p = Textos()
    p.feed(tpl)
    known = set(TR["pagina"]) | set(TR["iguales"])
    missing = [s for s in p.found if s not in known]
    unused = [s for s in TR["pagina"] if s not in p.found]
    for s in missing:
        print(f"  sin traducir: {s!r}")
    for s in unused:
        print(f"  traducción que ya no se usa: {s!r}")
    return not missing


# ---------- backlog: una sola fuente (mvp/Backlog del MVP.md) para el anexo del .md y del .html ----------
BACKLOG_MD = ROOT / "mvp" / "Backlog del MVP.md"
ENTREGA_MD = ROOT / "entrega.md"
REF_RE = re.compile(r'\[(E[0-6]|M(?:0[1-9]|1[0-8]))\]\(#(?:e[0-6]|m(?:0[1-9]|1[0-8]))(?: "[^"]*")?\)')


def parse_backlog():
    """Épicas, historias, introducción, cifras globales y orden del backlog del MVP."""
    text = BACKLOG_MD.read_text(encoding="utf-8")
    epics, intro, order, sec = [], [], [], None
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"^## (E\d) · (.+?) — ([\d,]+) j$", s)
        if m:
            epics.append({"id": m[1], "name": m[2], "days": m[3], "stories": []})
            sec = "epic"
        elif s == "## Orden":
            sec = "order"
        elif s.startswith("# "):
            sec = "intro"
        elif s.startswith("---"):
            sec = None
        elif sec == "epic" and re.match(r"^\| M\d\d ", s):
            sid, days, title, crit = [c.strip() for c in s.strip("|").split("|")]
            epics[-1]["stories"].append({"id": sid, "days": days, "title": title, "crit": crit, "epic": epics[-1]["id"]})
        elif sec == "intro" and s and not s.startswith(("*Plan", "Ver también")):
            intro.append(s)
        elif sec == "order" and s:
            order.append(s)
    stories = {st["id"]: st for e in epics for st in e["stories"]}
    m = re.search(r"≈ ([\d,]+) jornadas\*\* — unas (\d+) h .*objetivo: (\d+) semanas a (\d+) h", " ".join(intro))
    facts = {"days": m[1], "hours": m[2], "weeks": m[3], "week_h": m[4]}
    total = sum(float(e["days"].replace(",", ".")) for e in epics)
    if abs(total - float(facts["days"].replace(",", "."))) > 0.01:
        sys.exit(f"El total de jornadas del backlog ({facts['days']}) no cuadra con la suma de las épicas ({total})")
    return epics, stories, intro, order, facts


def md_inline_html(s):
    """El poco Markdown que usa el backlog (**negrita**) pasado a HTML."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escape(s, quote=False))


def ref_title(code, epics, stories):
    if code.startswith("M"):
        st = stories[code]
        return f"{st['title']} · {st['epic']} · {st['days']} j"
    e = next(e for e in epics if e["id"] == code)
    ids = [st["id"] for st in e["stories"]]
    rng = ids[0] if len(ids) == 1 else f"{ids[0]}–{ids[-1]}"
    return f"{e['name']} · {e['days']} j · {rng}"


def gh_slug(heading):
    """Ancla que GitHub genera para un título de Markdown."""
    s = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return s.replace(" ", "-")


def sync_md(epics, stories, intro, order):
    """Rehace en entrega.md el anexo del backlog y los títulos de los enlaces [M03](#m03 "…")."""
    md = ENTREGA_MD.read_text(encoding="utf-8")
    start, end = "<!-- backlog:inicio -->", "<!-- backlog:fin -->"
    before, rest = md.split(start)
    _, after = rest.split(end)

    # Dónde se cita cada código: sección ## (fuera del anexo) en la que aparece su enlace
    cited, section = {}, None
    for line in (before + after).splitlines():
        h = re.match(r"^## (.+)$", line)
        if h:
            section = h[1].strip()
        for m in REF_RE.finditer(line):
            secs = cited.setdefault(m[1], [])
            if section and section not in secs:
                secs.append(section)

    def where(code):
        out = []
        for s in cited.get(code, []):
            n = re.match(r"^(\d)\. ", s)
            out.append(f"[{'§ ' + n[1] if n else s.split()[0]}](#{gh_slug(s)})")
        return " · ".join(out) or "—"

    lines = [start, "", "## Anexo · Backlog del MVP", "",
             "Copiado de `mvp/Backlog del MVP.md` por `python3 scripts/diagramas.py` (no se edita a mano). "
             "Los códigos de épica (E0–E6) y de historia (M01–M18) que aparecen en la entrega enlazan aquí, "
             "y al pasar el ratón por ellos se ve de qué tratan. La columna «Se cita en» lleva a las secciones que los mencionan.", ""]
    for p in intro:
        lines += [p, ""]
    lines += ["| Épica | Jornadas | Historias | Se cita en |", "|---|---|---|---|"]
    for e in epics:
        ids = ", ".join(f"[{st['id']}](#{st['id'].lower()})" for st in e["stories"])
        lines.append(f"| [{e['id']} · {e['name']}](#{e['id'].lower()}) | {e['days']} | {ids} | {where(e['id'])} |")
    lines += ["", "**Orden:** " + order[0], ""]
    for p in order[1:]:
        lines += [p, ""]
    for e in epics:
        lines += [f'<a id="{e["id"].lower()}"></a>', "", f"### {e['id']} · {e['name']} — {e['days']} j", "",
                  "| ID | Jornadas | Historia | Criterio de aceptación | Se cita en |", "|---|---|---|---|---|"]
        for st in e["stories"]:
            lines.append(f'| <a id="{st["id"].lower()}"></a>{st["id"]} | {st["days"]} | {st["title"]} | {st["crit"]} | {where(st["id"])} |')
        lines.append("")
    lines.append(end)

    def fix(m):
        return f'[{m[1]}](#{m[1].lower()} "{ref_title(m[1], epics, stories)}")'

    new = REF_RE.sub(fix, before) + "\n".join(lines) + REF_RE.sub(fix, after)
    if new != md:
        ENTREGA_MD.write_text(new, encoding="utf-8")
    uncited = [c for c in [e["id"] for e in epics] + list(stories) if c not in cited]
    print("entrega.md · anexo del backlog" + (f" · sin citar: {', '.join(uncited)}" if uncited else ""))


def backlog_html(epics, order, facts):
    """Sección «Anexo · Backlog del MVP» de entrega.html."""
    n_st = sum(len(e["stories"]) for e in epics)
    h = ['    <div class="bl-overview card">',
         '      <div class="bl-facts">',
         f'        <div><b>{len(epics)}</b><span>épicas</span></div>',
         f'        <div><b>{n_st}</b><span>historias</span></div>',
         f'        <div><b>≈ {facts["days"]}</b><span>jornadas · unas {facts["hours"]} h</span></div>',
         f'        <div><b>{facts["weeks"]}</b><span>semanas a {facts["week_h"]} h</span></div>',
         '      </div>',
         '      <div class="bl-bar" role="list" aria-label="Jornadas por épica">']
    for e in epics:
        d = float(e["days"].replace(",", "."))
        h.append(f'        <a role="listitem" href="#bl-{e["id"].lower()}" class="bl-seg" style="flex-grow:{d}" data-bl="{e["id"]}">'
                 f'<b>{e["id"]}</b><span>{e["days"]} j</span></a>')
    h += ['      </div>',
          f'      <p class="small muted bl-order"><strong>Orden:</strong> {md_inline_html(order[0])}. {md_inline_html(" ".join(order[1:]))}</p>',
          '    </div>']
    for e in epics:
        h += [f'    <div class="bl-epic" id="bl-{e["id"].lower()}">',
              f'      <div class="bl-epic-head"><span class="bl-code">{e["id"]}</span><h3>{escape(e["name"])}</h3><span class="bl-days">{e["days"]} j</span></div>',
              '      <p class="bl-epic-cite small muted">Se cita en: <span class="bl-refs"></span></p>',
              '      <div class="table-wrap"><table class="bl-table">',
              '        <thead><tr><th>ID</th><th>Historia</th><th>Criterio de aceptación</th><th class="num">Jornadas</th><th>Se cita en</th></tr></thead>',
              '        <tbody>']
        for st in e["stories"]:
            h.append(f'          <tr id="bl-{st["id"].lower()}" data-epic="{e["id"]}"><td class="bl-id">{st["id"]}</td>'
                     f'<td class="bl-title">{escape(st["title"])}</td><td class="bl-crit">{escape(st["crit"])}</td>'
                     f'<td class="num bl-d">{st["days"]}</td><td class="bl-refs"></td></tr>')
        h += ['        </tbody>', '      </table></div>', '    </div>']
    return "\n".join(h)


def build_html():
    epics, stories, intro, order, facts = parse_backlog()
    sync_md(epics, stories, intro, order)
    tpl = (ROOT / "scripts" / "plantilla_entrega.html").read_text(encoding="utf-8")
    tpl = tpl.replace("{{BACKLOG}}", backlog_html(epics, order, facts))
    ok = check_translations(tpl)
    en = json.dumps(TR["pagina"], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (tpl.replace("{{SVG_A}}", a.svg("es") + "\n" + a.svg("en"))
               .replace("{{SVG_B}}", b.svg("es") + "\n" + b.svg("en"))
               .replace("{{I18N_EN}}", en))
    (ROOT / "entrega.html").write_text(html, encoding="utf-8")
    print("entrega.html" + ("" if ok else " · faltan traducciones al inglés (ver arriba)"))


if __name__ == "__main__":
    a.write()
    b.write()
    build_html()

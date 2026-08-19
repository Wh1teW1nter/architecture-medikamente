#!/usr/bin/env python3
"""Generate cutover flowchart for Task5."""

import os
from xml.sax.saxutils import escape

BASE = os.path.dirname(os.path.abspath(__file__))

STYLE_PHASE = "rounded=1;whiteSpace=wrap;html=1;fillColor=#DAE8FC;strokeColor=#6C8EBF;fontStyle=1;fontSize=12;"
STYLE_STEP = "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFF2CC;strokeColor=#D6B656;fontSize=10;"
STYLE_GATE = "rhombus;whiteSpace=wrap;html=1;fillColor=#F8CECC;strokeColor=#B85450;fontSize=10;"
STYLE_CUTOVER = "rounded=1;whiteSpace=wrap;html=1;fillColor=#D5E8D4;strokeColor=#82B366;fontStyle=1;fontSize=11;"
STYLE_EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;fontSize=9;"
STYLE_TITLE = "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=15;"


def cell(cid, value, style, x, y, w, h):
    return (
        f'        <mxCell id="{cid}" value="{escape(value)}" style="{style}" '
        f'vertex="1" parent="1">\n'
        f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>\n'
        f"        </mxCell>"
    )


def edge(eid, source, target, label=""):
    return (
        f'        <mxCell id="{eid}" value="{escape(label)}" style="{STYLE_EDGE}" edge="1" '
        f'parent="1" source="{source}" target="{target}">\n'
        f'          <mxGeometry relative="1" as="geometry"/>\n'
        f"        </mxCell>"
    )


def main():
    cells = [
        cell("title", "Cutover-план: Branch by Abstraction — «Медикаменте»", STYLE_TITLE, 250, 15, 700, 30),

        # Phase 0
        cell("p0", "PHASE 0&#xa;Подготовка&#xa;(нед. 1–4)", STYLE_PHASE, 40, 70, 130, 60),
        cell("p0a", "Data Inventory + Dedup", STYLE_STEP, 200, 60, 140, 35),
        cell("p0b", "K8s + PG + Gateway", STYLE_STEP, 200, 100, 140, 35),
        cell("p0c", "Abstraction Layer", STYLE_STEP, 360, 60, 130, 35),
        cell("p0d", "Backup + Rollback test", STYLE_STEP, 360, 100, 130, 35),
        cell("g0", "Go/No-Go&#xa;G0", STYLE_GATE, 520, 75, 90, 60),

        # Phase 1
        cell("p1", "PHASE 1&#xa;MVP&#xa;(нед. 5–11)", STYLE_PHASE, 40, 200, 130, 60),
        cell("p1a", "ETL Patients + Scheduling", STYLE_STEP, 200, 190, 150, 35),
        cell("p1b", "Deploy Portal + Services", STYLE_STEP, 200, 235, 150, 35),
        cell("p1c", "Parallel Run 2 нед.", STYLE_STEP, 370, 190, 130, 35),
        cell("p1d", "CUTOVER Scheduling", STYLE_CUTOVER, 370, 235, 130, 35),
        cell("g1", "Go/No-Go&#xa;G1", STYLE_GATE, 530, 200, 90, 60),

        # Phase 2
        cell("p2", "PHASE 2&#xa;(мес. 4–8)", STYLE_PHASE, 40, 330, 130, 60),
        cell("p2a", "Billing + Payment GW", STYLE_STEP, 200, 320, 140, 35),
        cell("p2b", "Medical Records ETL", STYLE_STEP, 200, 365, 140, 35),
        cell("p2c", "Lab API", STYLE_STEP, 360, 320, 110, 35),
        cell("p2d", "Cutover per domain", STYLE_CUTOVER, 360, 365, 120, 35),
        cell("g2", "Go/No-Go&#xa;G2–G3", STYLE_GATE, 500, 330, 90, 60),

        # Phase 3
        cell("p3", "PHASE 3&#xa;(мес. 9–12)", STYLE_PHASE, 40, 460, 130, 60),
        cell("p3a", "Analytics Layer", STYLE_STEP, 200, 450, 120, 35),
        cell("p3b", "Branch expansion", STYLE_STEP, 200, 495, 120, 35),
        cell("p3c", "Legacy decommission", STYLE_CUTOVER, 340, 450, 140, 35),
        cell("p3d", "Compliance audit", STYLE_STEP, 340, 495, 120, 35),
        cell("g3", "Go/No-Go&#xa;G4", STYLE_GATE, 500, 460, 90, 60),

        # Done
        cell("done", "✓ Migration&#xa;Complete", STYLE_CUTOVER, 640, 330, 100, 50),

        # Rollback box
        cell("rollback", "ROLLBACK:&#xa;Gateway → Legacy Adapter&#xa;Re-enable legacy write&#xa;Post-mortem 48h", "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8CECC;strokeColor=#B85450;fontSize=9;align=left;spacingLeft=5;", 640, 200, 160, 60),

        # Edges
        edge("e1", "p0", "p0a"), edge("e2", "p0a", "p0b"), edge("e3", "p0b", "p0c"),
        edge("e4", "p0c", "p0d"), edge("e5", "p0d", "g0"),
        edge("e6", "g0", "p1", "GO"), edge("e7", "p1", "p1a"), edge("e8", "p1a", "p1b"),
        edge("e9", "p1b", "p1c"), edge("e10", "p1c", "p1d"), edge("e11", "p1d", "g1"),
        edge("e12", "g1", "p2", "GO"), edge("e13", "p2", "p2a"), edge("e14", "p2a", "p2b"),
        edge("e15", "p2b", "p2c"), edge("e16", "p2c", "p2d"), edge("e17", "p2d", "g2"),
        edge("e18", "g2", "p3", "GO"), edge("e19", "p3", "p3a"), edge("e20", "p3a", "p3b"),
        edge("e21", "p3b", "p3c"), edge("e22", "p3c", "p3d"), edge("e23", "p3d", "g3"),
        edge("e24", "g3", "done", "GO"),
        edge("e25", "g1", "rollback", "NO-GO",),
        edge("e26", "g2", "rollback", "NO-GO"),

        cell("legend", "Стратегия: Branch by Abstraction | Parallel Run: 2 нед. per domain | Rollback: Gateway → Legacy Adapter", "text;html=1;strokeColor=#666666;fillColor=#F5F5F5;align=left;fontSize=10;spacingLeft=8;", 40, 560, 600, 25),
    ]

    content = f"""<mxfile host="app.diagrams.net" modified="2026-08-19T00:00:00.000Z" agent="Task5-Flowchart" version="24.0.0">
  <diagram name="Cutover-Flowchart" id="cutover-flow">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="900" pageHeight="620" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
{chr(10).join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>"""

    path = f"{BASE}/cutover-flowchart.drawio"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated {path}")


if __name__ == "__main__":
    main()

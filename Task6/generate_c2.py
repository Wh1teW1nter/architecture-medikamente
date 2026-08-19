#!/usr/bin/env python3
"""Generate C2 (Component) diagram for Classification Engine - Task6."""

import os
from xml.sax.saxutils import escape

BASE = os.path.dirname(os.path.abspath(__file__))

# C4 Component-like styles
STYLE_CONTAINER = "rounded=1;whiteSpace=wrap;html=1;fillColor=#1168BD;fontColor=#ffffff;strokeColor=#0E4884;fontStyle=1;fontSize=12;"
STYLE_COMPONENT = "rounded=1;whiteSpace=wrap;html=1;fillColor=#438DD5;fontColor=#ffffff;strokeColor=#3C7FC0;fontSize=10;"
STYLE_COMPONENT_ML = "rounded=1;whiteSpace=wrap;html=1;fillColor=#9C27B0;fontColor=#ffffff;strokeColor=#7B1FA2;fontSize=10;"
STYLE_COMPONENT_SEC = "rounded=1;whiteSpace=wrap;html=1;fillColor=#FF8C00;fontColor=#ffffff;strokeColor=#CC7000;fontSize=10;"
STYLE_ZONE = "rounded=1;whiteSpace=wrap;html=1;fillColor=#E1D5E7;strokeColor=#9673A6;fontSize=10;dashed=1;"
STYLE_EXTERNAL = "rounded=1;whiteSpace=wrap;html=1;fillColor=#999999;fontColor=#ffffff;strokeColor=#666666;fontSize=10;"
STYLE_BOUNDARY = "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#1168BD;dashed=1;dashPattern=8 4;fontStyle=1;fontSize=13;verticalAlign=top;align=left;spacingLeft=10;spacingTop=5;"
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
        cell("title", "C2: Data Classification Engine — «Медикаменте»&#xa;Компонентная диаграмма движка классификации перед загрузкой в Data Lake", STYLE_TITLE, 180, 10, 900, 40),

        # External sources
        cell("src1", "CRM / Patients&#xa;[Source]", STYLE_EXTERNAL, 40, 120, 110, 45),
        cell("src2", "Billing&#xa;[Source]", STYLE_EXTERNAL, 40, 180, 110, 45),
        cell("src3", "Medical Records&#xa;[Source]", STYLE_EXTERNAL, 40, 240, 110, 45),
        cell("src4", "Lab Results&#xa;[Source]", STYLE_EXTERNAL, 40, 300, 110, 45),

        # Landing Zone
        cell("landing", "Landing Zone&#xa;[MinIO]&#xa;raw batches", STYLE_ZONE, 200, 200, 120, 55),

        # Classification Engine boundary
        cell("bnd", "Classification Engine [Container]", STYLE_BOUNDARY, 360, 70, 520, 420),

        # Orchestrator
        cell("orch", "Pipeline Orchestrator&#xa;[Airflow]", STYLE_COMPONENT, 380, 100, 140, 45),

        # Core components - row 1
        cell("schema", "Schema Discovery&#xa;Service", STYLE_COMPONENT, 380, 170, 130, 45),
        cell("registry", "Schema Registry&#xa;[Confluent/OM]", STYLE_COMPONENT, 530, 170, 130, 45),
        cell("auto", "Auto-Classifier&#xa;Service", STYLE_COMPONENT_ML, 680, 170, 130, 45),

        # Core components - row 2
        cell("rules", "Rule Engine&#xa;(R01–R09)", STYLE_COMPONENT, 380, 240, 110, 45),
        cell("ml", "ML Classifier&#xa;(NER + Content)", STYLE_COMPONENT_ML, 510, 240, 120, 45),
        cell("tag", "Tag Assigner&#xa;Service", STYLE_COMPONENT, 650, 240, 120, 45),

        # Core components - row 3
        cell("opa", "Policy Validator&#xa;[OPA]", STYLE_COMPONENT_SEC, 380, 310, 120, 45),
        cell("router", "Routing Engine", STYLE_COMPONENT, 520, 310, 110, 45),
        cell("anon", "Anonymization&#xa;Transform", STYLE_COMPONENT, 650, 310, 120, 45),

        # Core components - row 4
        cell("quar", "Quarantine&#xa;Manager", STYLE_COMPONENT_SEC, 380, 380, 120, 45),
        cell("lineage", "Lineage Registrar&#xa;[OpenMetadata]", STYLE_COMPONENT, 520, 380, 130, 45),
        cell("metrics", "Metrics Collector&#xa;[Victoria Metrics]", STYLE_COMPONENT, 670, 380, 140, 45),

        # Manual review
        cell("dpo", "DPO Review UI&#xa;[Manual Queue]", STYLE_EXTERNAL, 380, 440, 130, 40),

        # Data Lake zones
        cell("z_trusted", "Trusted Zone&#xa;C0–C2 tagged", STYLE_ZONE, 960, 120, 120, 50),
        cell("z_restricted", "Restricted Vault&#xa;C2–C3 encrypted", STYLE_ZONE, 960, 190, 130, 50),
        cell("z_analytics", "Analytics Zone&#xa;C0–C1 anonymized", STYLE_ZONE, 960, 260, 130, 50),
        cell("z_quarantine", "Quarantine Zone&#xa;unclassified", STYLE_ZONE, 960, 330, 120, 50),
        cell("z_audit", "Audit Log Zone&#xa;classification metadata", STYLE_ZONE, 960, 400, 130, 50),

        # Downstream
        cell("ch", "ClickHouse&#xa;[OLAP]", STYLE_EXTERNAL, 1120, 260, 100, 45),
        cell("bi", "BI / ML Platform", STYLE_EXTERNAL, 1120, 330, 110, 45),

        # Vault
        cell("vault", "HashiCorp Vault&#xa;[Keys]", STYLE_EXTERNAL, 680, 440, 110, 40),

        # Edges - sources to landing
        edge("e1", "src1", "landing", "batch"),
        edge("e2", "src2", "landing"),
        edge("e3", "src3", "landing"),
        edge("e4", "src4", "landing"),

        # Landing to engine
        edge("e5", "landing", "orch", "trigger"),

        # Pipeline flow
        edge("e6", "orch", "schema", "1. infer"),
        edge("e7", "schema", "registry", "register/diff"),
        edge("e8", "schema", "auto", "2. classify"),
        edge("e9", "auto", "rules", "rules"),
        edge("e10", "auto", "ml", "ML"),
        edge("e11", "rules", "tag", "3. tags"),
        edge("e12", "ml", "tag"),
        edge("e13", "tag", "opa", "4. validate"),
        edge("e14", "opa", "router", "5. route"),
        edge("e15", "router", "anon", "if analytics"),
        edge("e16", "router", "quar", "if fail"),
        edge("e17", "quar", "dpo", "review"),
        edge("e18", "router", "lineage", "6. lineage"),
        edge("e19", "lineage", "metrics", "7. metrics"),

        # To zones
        edge("e20", "router", "z_trusted", "C0–C2"),
        edge("e21", "router", "z_restricted", "C2–C3"),
        edge("e22", "anon", "z_analytics", "anonymized"),
        edge("e23", "quar", "z_quarantine"),
        edge("e24", "lineage", "z_audit"),

        # Downstream
        edge("e25", "z_analytics", "ch", "query"),
        edge("e26", "ch", "bi"),

        # Vault
        edge("e27", "vault", "z_restricted", "DEK",),
        edge("e28", "vault", "anon", "salt"),

        # Legend
        cell("legend", "Privacy by Design: C3 → never Analytics without Anonymization | Quarantine if confidence &lt; 0.70 | Schema drift → auto re-classify", "text;html=1;strokeColor=#666666;fillColor=#F5F5F5;align=left;fontSize=9;spacingLeft=8;", 360, 500, 520, 30),
    ]

    content = f"""<mxfile host="app.diagrams.net" modified="2026-08-19T00:00:00.000Z" agent="Task6-C2-Generator" version="24.0.0">
  <diagram name="C2-Classification-Engine" id="c2-classification">
    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1300" pageHeight="560" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
{chr(10).join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>"""

    path = f"{BASE}/c2-classification-engine.drawio"
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated {path}")


if __name__ == "__main__":
    main()

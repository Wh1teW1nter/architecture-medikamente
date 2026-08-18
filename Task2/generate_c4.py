#!/usr/bin/env python3
"""Generate C4 diagrams (Context + Container) for Medicamente Task2."""

import os
from xml.sax.saxutils import escape

BASE = os.path.dirname(os.path.abspath(__file__))

# C4-like styles for draw.io
STYLE_PERSON = "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fillColor=#08427B;fontColor=#ffffff;strokeColor=#052E56;"
STYLE_SYSTEM = "rounded=1;whiteSpace=wrap;html=1;fillColor=#1168BD;fontColor=#ffffff;strokeColor=#0E4884;fontStyle=1;fontSize=12;"
STYLE_SYSTEM_EXT = "rounded=1;whiteSpace=wrap;html=1;fillColor=#999999;fontColor=#ffffff;strokeColor=#666666;fontStyle=1;fontSize=11;"
STYLE_CONTAINER = "rounded=1;whiteSpace=wrap;html=1;fillColor=#438DD5;fontColor=#ffffff;strokeColor=#3C7FC0;fontSize=10;"
STYLE_CONTAINER_PBD = "rounded=1;whiteSpace=wrap;html=1;fillColor=#6DB33F;fontColor=#ffffff;strokeColor=#5A9933;fontSize=10;dashed=0;"
STYLE_CONTAINER_SEC = "rounded=1;whiteSpace=wrap;html=1;fillColor=#FF8C00;fontColor=#ffffff;strokeColor=#CC7000;fontSize=10;"
STYLE_CONTAINER_DATA = "rounded=1;whiteSpace=wrap;html=1;fillColor=#999999;fontColor=#ffffff;strokeColor=#666666;fontSize=10;"
STYLE_CONTAINER_ANALYTICS = "rounded=1;whiteSpace=wrap;html=1;fillColor=#9C27B0;fontColor=#ffffff;strokeColor=#7B1FA2;fontSize=10;"
STYLE_BOUNDARY = "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#666666;dashed=1;dashPattern=8 4;fontStyle=1;fontSize=13;verticalAlign=top;align=left;spacingLeft=10;spacingTop=5;"
STYLE_EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;fontSize=10;"
STYLE_TITLE = "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=16;"


def cell(cid, value, style, x, y, w, h, parent="1", vertex=True):
    v = "1" if vertex else "0"
    return (
        f'        <mxCell id="{cid}" value="{escape(value)}" style="{style}" '
        f'vertex="{v}" parent="{parent}">\n'
        f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>\n'
        f"        </mxCell>"
    )


def edge(eid, source, target, label="", parent="1"):
    return (
        f'        <mxCell id="{eid}" value="{escape(label)}" style="{STYLE_EDGE}" edge="1" '
        f'parent="{parent}" source="{source}" target="{target}">\n'
        f'          <mxGeometry relative="1" as="geometry"/>\n'
        f"        </mxCell>"
    )


def wrap(name, cells, page_w=1400, page_h=1000):
    return f"""<mxfile host="app.diagrams.net" modified="2026-08-18T00:00:00.000Z" agent="Task2-C4-Generator" version="24.0.0">
  <diagram name="{escape(name)}" id="c4-{escape(name)}">
    <mxGraphModel dx="1400" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{page_w}" pageHeight="{page_h}" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
{chr(10).join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>"""


def write(path, name, cells, pw=1400, ph=1000):
    with open(path, "w", encoding="utf-8") as f:
        f.write(wrap(name, cells, pw, ph))


def c4_context():
    """C4 Level 1 — System Context Diagram (To-Be)."""
    cells = [
        cell("title", "C4 Level 1: System Context — Платформа «Медикаменте» (To-Be)", STYLE_TITLE, 350, 20, 700, 30),

        # People (left side)
        cell("p1", "Пациент", STYLE_PERSON, 80, 120, 40, 80),
        cell("p2", "Врач", STYLE_PERSON, 80, 280, 40, 80),
        cell("p3", "Ресепшен", STYLE_PERSON, 80, 420, 40, 80),
        cell("p4", "Кассир", STYLE_PERSON, 80, 560, 40, 80),
        cell("p5", "Бухгалтер", STYLE_PERSON, 80, 700, 40, 80),
        cell("p6", "Склад", STYLE_PERSON, 80, 840, 40, 80),

        # Central system
        cell("sys", "Платформа&#xa;«Медикаменте»&#xa;&#xa;[Software System]&#xa;&#xa;Единая система управления&#xa;медицинскими данными с&#xa;Privacy by Design:&#xa;порталы, CRM, scheduling,&#xa;мед. карты, billing,&#xa;privacy governance,&#xa;analytics layer", STYLE_SYSTEM, 480, 300, 320, 200),

        # External systems (right side)
        cell("ext1", "Медицинская&#xa;лаборатория&#xa;[External System]", STYLE_SYSTEM_EXT, 1050, 120, 180, 70),
        cell("ext2", "Платёжный&#xa;провайдер&#xa;[External System]", STYLE_SYSTEM_EXT, 1050, 280, 180, 70),
        cell("ext3", "1С: Предприятие&#xa;(Бухгалтерия,&#xa;Торговля и склад)&#xa;[External System]", STYLE_SYSTEM_EXT, 1050, 440, 180, 90),
        cell("ext4", "Партнёры&#xa;[External System]", STYLE_SYSTEM_EXT, 1050, 600, 180, 70),
        cell("ext5", "Notification&#xa;Providers&#xa;(SMS, Push, Voice)&#xa;[External System]", STYLE_SYSTEM_EXT, 1050, 760, 180, 80),

        # Relationships — people to system
        edge("r1", "p1", "sys", "Запись на приём, просмотр своих данных&#xa;[HTTPS / Mobile App]"),
        edge("r2", "p2", "sys", "Мед. карты, расписание&#xa;[HTTPS / Staff Portal]"),
        edge("r3", "p3", "sys", "Регистрация, управление записями&#xa;[HTTPS / Reception Portal]"),
        edge("r4", "p4", "sys", "Приём оплаты&#xa;[HTTPS / POS]"),
        edge("r5", "p5", "sys", "Бухгалтерия, отчёты&#xa;[HTTPS / Staff Portal]"),
        edge("r6", "p6", "sys", "Учёт ТМЦ&#xa;[HTTPS / Staff Portal]"),

        # Relationships — system to external
        edge("r7", "sys", "ext1", "Результаты анализов&#xa;[mTLS API, field-level ACL]"),
        edge("r8", "sys", "ext2", "Платежи&#xa;[TLS, PCI DSS, tokenized]"),
        edge("r9", "sys", "ext3", "Sync финансов и ТМЦ&#xa;[TLS adapter]"),
        edge("r10", "sys", "ext4", "Интеграции&#xa;[API Gateway, tag inheritance]"),
        edge("r11", "sys", "ext5", "Напоминания, оповещения&#xa;[TLS, tokenized patient ref]"),

        # Legend
        cell("legend", "Privacy by Design: все потоки PII/PHI — через API Gateway,&#xa;с шифрованием (TLS), RBAC/ABAC, audit log и тегированием данных.", "text;html=1;strokeColor=none;fillColor=#FFF2CC;align=left;fontSize=11;spacingLeft=5;", 480, 540, 320, 50),
    ]
    write(f"{BASE}/c4-context-to-be.drawio", "C4-Context-ToBe", cells, 1300, 980)


def c4_container():
    """C4 Level 2 — Container Diagram (To-Be) with Privacy by Design blocks."""
    cells = [
        cell("title", "C4 Level 2: Container Diagram — Платформа «Медикаменте» (To-Be)", STYLE_TITLE, 300, 10, 800, 30),

        # Boundary
        cell("bnd", "Платформа «Медикаменте»", STYLE_BOUNDARY, 200, 50, 1100, 920),

        # People (outside boundary)
        cell("p1", "Пациент", STYLE_PERSON, 30, 200, 40, 80),
        cell("p2", "Сотрудники", STYLE_PERSON, 30, 500, 40, 80),

        # Integration Layer
        cell("gw", "API Gateway&#xa;[Kong]&#xa;TLS, rate limit, auth", STYLE_CONTAINER_SEC, 250, 80, 160, 60),

        # Privacy Governance Layer
        cell("tag", "Tagging Service&#xa;+ OpenMetadata", STYLE_CONTAINER_PBD, 250, 180, 150, 50),
        cell("consent", "Consent&#xa;Management", STYLE_CONTAINER_PBD, 420, 180, 130, 50),
        cell("opa", "Policy Engine&#xa;[OPA]", STYLE_CONTAINER_PBD, 570, 180, 120, 50),
        cell("dsr", "Data Subject&#xa;Rights Service", STYLE_CONTAINER_PBD, 710, 180, 140, 50),

        # Security Layer
        cell("iam", "IAM&#xa;[Keycloak]", STYLE_CONTAINER_SEC, 250, 260, 120, 50),
        cell("vault", "Vault&#xa;(keys)", STYLE_CONTAINER_SEC, 390, 260, 100, 50),
        cell("audit", "Audit Service&#xa;→ Elasticsearch", STYLE_CONTAINER_SEC, 510, 260, 150, 50),
        cell("siem", "SIEM / Alerting&#xa;[Victoria Metrics]", STYLE_CONTAINER_SEC, 680, 260, 160, 50),

        # Business Application Layer
        cell("portal_p", "Patient Portal&#xa;+ Mobile App", STYLE_CONTAINER, 250, 370, 140, 50),
        cell("portal_r", "Reception&#xa;Portal", STYLE_CONTAINER, 410, 370, 120, 50),
        cell("crm", "CRM&#xa;Service", STYLE_CONTAINER, 550, 370, 100, 50),
        cell("sched", "Scheduling&#xa;Service", STYLE_CONTAINER, 670, 370, 120, 50),
        cell("med", "Medical Records&#xa;Service", STYLE_CONTAINER, 810, 370, 140, 50),
        cell("bill", "Billing /&#xa;Payment Service", STYLE_CONTAINER, 970, 370, 130, 50),
        cell("notif", "Notification&#xa;Service", STYLE_CONTAINER, 250, 440, 130, 50),
        cell("inv", "Inventory&#xa;Service", STYLE_CONTAINER, 400, 440, 120, 50),

        # Data Domain Layer
        cell("db1", "patients_db&#xa;[PostgreSQL]", STYLE_CONTAINER_DATA, 250, 540, 120, 50),
        cell("db2", "medical_records_db&#xa;[PostgreSQL]", STYLE_CONTAINER_DATA, 390, 540, 150, 50),
        cell("db3", "scheduling_db&#xa;[PostgreSQL]", STYLE_CONTAINER_DATA, 560, 540, 130, 50),
        cell("db4", "billing_db&#xa;[PostgreSQL]", STYLE_CONTAINER_DATA, 710, 540, 120, 50),
        cell("db5", "lab_db&#xa;[PostgreSQL]", STYLE_CONTAINER_DATA, 850, 540, 110, 50),
        cell("obj", "Object Storage&#xa;[encrypted scans]", STYLE_CONTAINER_DATA, 980, 540, 140, 50),

        # Analytics Layer
        cell("pipe", "Anonymization&#xa;Pipeline", STYLE_CONTAINER_ANALYTICS, 250, 660, 140, 50),
        cell("lake", "Data Lake&#xa;(Raw → Trusted → Analytics)", STYLE_CONTAINER_ANALYTICS, 410, 660, 200, 50),
        cell("ch", "ClickHouse&#xa;(OLAP)", STYLE_CONTAINER_ANALYTICS, 630, 660, 120, 50),
        cell("bi", "BI / ML / AI&#xa;Platform", STYLE_CONTAINER_ANALYTICS, 770, 660, 130, 50),

        # External (outside boundary, right)
        cell("ext_lab", "Laboratory", STYLE_SYSTEM_EXT, 1320, 370, 120, 50),
        cell("ext_pay", "Payment&#xa;Provider", STYLE_SYSTEM_EXT, 1320, 450, 120, 50),

        # Key edges
        edge("e1", "p1", "gw", "HTTPS"),
        edge("e2", "p2", "gw", "HTTPS"),
        edge("e3", "gw", "iam", "Auth"),
        edge("e4", "gw", "opa", "Policy check"),
        edge("e5", "gw", "portal_p", "API"),
        edge("e6", "gw", "med", "API"),
        edge("e7", "crm", "consent", "Consent check"),
        edge("e8", "med", "opa", "ABAC"),
        edge("e9", "med", "db2", "PHI [encrypted]"),
        edge("e10", "crm", "db1", "PII [encrypted]"),
        edge("e11", "sched", "db3", "Bookings"),
        edge("e12", "bill", "db4", "Financial"),
        edge("e13", "med", "audit", "Audit events"),
        edge("e14", "db1", "pipe", "CDC"),
        edge("e15", "db4", "pipe", "CDC"),
        edge("e16", "pipe", "lake", "Anonymized"),
        edge("e17", "lake", "ch", "Analytics zone"),
        edge("e18", "ch", "bi", "Queries"),
        edge("e19", "tag", "opa", "Tags"),
        edge("e20", "med", "ext_lab", "mTLS API"),
        edge("e21", "bill", "ext_pay", "PCI DSS"),

        # Layer labels
        cell("lbl1", "Integration Layer", "text;html=1;strokeColor=none;fillColor=none;fontStyle=2;fontSize=11;", 210, 60, 120, 20),
        cell("lbl2", "Privacy Governance Layer", "text;html=1;strokeColor=none;fillColor=none;fontStyle=2;fontSize=11;fontColor=#6DB33F;", 210, 160, 170, 20),
        cell("lbl3", "Security Layer", "text;html=1;strokeColor=none;fillColor=none;fontStyle=2;fontSize=11;fontColor=#FF8C00;", 210, 240, 100, 20),
        cell("lbl4", "Business Application Layer", "text;html=1;strokeColor=none;fillColor=none;fontStyle=2;fontSize=11;", 210, 350, 180, 20),
        cell("lbl5", "Data Domain Layer", "text;html=1;strokeColor=none;fillColor=none;fontStyle=2;fontSize=11;", 210, 520, 120, 20),
        cell("lbl6", "Analytics Layer (Privacy-preserving)", "text;html=1;strokeColor=none;fillColor=none;fontStyle=2;fontSize=11;fontColor=#9C27B0;", 210, 640, 220, 20),
    ]
    write(f"{BASE}/c4-container-to-be.drawio", "C4-Container-ToBe", cells, 1500, 1000)


if __name__ == "__main__":
    c4_context()
    c4_container()
    print("Generated C4 Context + Container diagrams.")

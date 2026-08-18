#!/usr/bin/env python3
"""Generate Ishikawa (fishbone) diagram for Medicamente Task4."""

import os
from xml.sax.saxutils import escape

BASE = os.path.dirname(os.path.abspath(__file__))

STYLE_SPINE = "endArrow=classic;html=1;strokeWidth=3;strokeColor=#333333;"
STYLE_BONE = "endArrow=none;html=1;strokeWidth=2;strokeColor=#666666;"
STYLE_CATEGORY = "rounded=1;whiteSpace=wrap;html=1;fillColor=#DAE8FC;strokeColor=#6C8EBF;fontStyle=1;fontSize=11;"
STYLE_CAUSE = "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFF2CC;strokeColor=#D6B656;fontSize=10;align=left;spacingLeft=5;"
STYLE_EFFECT = "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8CECC;strokeColor=#B85450;fontStyle=1;fontSize=12;"
STYLE_TITLE = "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=16;"


def cell(cid, value, style, x, y, w, h, parent="1", vertex=True):
    return (
        f'        <mxCell id="{cid}" value="{escape(value)}" style="{style}" '
        f'vertex="1" parent="{parent}">\n'
        f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>\n'
        f"        </mxCell>"
    )


def edge(eid, source, target, style=STYLE_BONE):
    return (
        f'        <mxCell id="{eid}" style="{style}" edge="1" '
        f'parent="1" source="{source}" target="{target}">\n'
        f'          <mxGeometry relative="1" as="geometry"/>\n'
        f"        </mxCell>"
    )


def wrap(cells):
    return f"""<mxfile host="app.diagrams.net" modified="2026-08-18T00:00:00.000Z" agent="Task4-Ishikawa" version="24.0.0">
  <diagram name="Ishikawa-Migration-Bottlenecks" id="ishikawa-migration">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="1100" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
{chr(10).join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>"""


def build():
    cells = [
        cell("title", "Диаграмма Исикавы: узкие места при миграции «Медикаменте»&#xa;As-Is (монолит + Excel + 1С) → To-Be (микросервисы + PostgreSQL + K8s)", STYLE_TITLE, 300, 15, 900, 40),

        # Spine (horizontal line to effect)
        cell("spine_h", "", "endArrow=none;html=1;strokeWidth=3;strokeColor=#333333;", 200, 520, 900, 10),
        cell("spine_v", "", "endArrow=none;html=1;strokeWidth=3;strokeColor=#333333;", 1095, 520, 10, 10),

        # Effect (fish head)
        cell("effect", "Эффект:&#xa;Снижение производительности,&#xa;простои и потеря данных&#xa;при миграции на новую&#xa;архитектуру", STYLE_EFFECT, 1120, 460, 200, 100),

        # ── TOP BONES (3 categories) ──

        # 1. Infrastructure (top-left)
        cell("cat1", "Инфраструктура", STYLE_CATEGORY, 80, 200, 140, 35),
        cell("cat1_bone", "", STYLE_BONE, 150, 235, 10, 10),
        cell("c1_1", "Один физический сервер&#xa;(единая точка отказа)", STYLE_CAUSE, 20, 100, 170, 40),
        cell("c1_2", "1С в файловом режиме&#xa;(блокировки при росте)", STYLE_CAUSE, 20, 150, 170, 40),
        cell("c1_3", "Нет K8s-кластера&#xa;(IT из 3 человек)", STYLE_CAUSE, 210, 100, 170, 40),
        cell("c1_4", "Дисковая подсистема&#xa;общего файлового сервера", STYLE_CAUSE, 210, 150, 170, 40),
        cell("c1_5", "Нет резервного ЦОД /&#xa;филиалы без infra", STYLE_CAUSE, 115, 50, 180, 40),

        # 2. Software (top-center)
        cell("cat2", "Программное&#xa;обеспечение", STYLE_CATEGORY, 480, 200, 140, 35),
        cell("c2_1", "Excel как БД&#xa;(нет ACID, блокировки)", STYLE_CAUSE, 400, 80, 170, 40),
        cell("c2_2", "Дублирование данных&#xa;Excel + 1С", STYLE_CAUSE, 400, 130, 170, 40),
        cell("c2_3", "Монолит AD + Exchange&#xa;+ файлы + 1С на одном хосте", STYLE_CAUSE, 590, 80, 180, 40),
        cell("c2_4", "Нет API-слоя&#xa;(вся логика в файлах)", STYLE_CAUSE, 590, 130, 170, 40),
        cell("c2_5", "Legacy OLE/TCP&#xa;(ККМ → 1С)", STYLE_CAUSE, 490, 40, 170, 40),

        # 3. Data (top-right)
        cell("cat3", "Данные", STYLE_CATEGORY, 870, 200, 120, 35),
        cell("c3_1", "PHI/PII без классификации&#xa;(50+ GB разрозненно)", STYLE_CAUSE, 820, 80, 190, 40),
        cell("c3_2", "Нет единого&#xa;формата (Excel/PDF/JPG)", STYLE_CAUSE, 820, 130, 190, 40),
        cell("c3_3", "5× рост объёма&#xa;при открытии филиалов", STYLE_CAUSE, 1030, 80, 170, 40),
        cell("c3_4", "Нет Data Lineage&#xa;(неизвестен scope миграции)", STYLE_CAUSE, 1030, 130, 180, 40),
        cell("c3_5", "Расхождение данных&#xa;между системами", STYLE_CAUSE, 920, 40, 180, 40),

        # ── BOTTOM BONES (3 categories) ──

        # 4. Integration (bottom-left)
        cell("cat4", "Интеграция", STYLE_CATEGORY, 80, 780, 120, 35),
        cell("c4_1", "OLE-интеграция 1С ↔ ККМ&#xa;(нельзя мигрировать as-is)", STYLE_CAUSE, 20, 830, 190, 40),
        cell("c4_2", "Лаборатория без API&#xa;(ручной перенос)", STYLE_CAUSE, 20, 880, 170, 40),
        cell("c4_3", "1С ↔ новая система&#xa;(нет sync adapter)", STYLE_CAUSE, 210, 830, 180, 40),
        cell("c4_4", "Параллельная работа&#xa;старой и новой системы", STYLE_CAUSE, 210, 880, 180, 40),
        cell("c4_5", "Exchange / AD зависимости&#xa;всех сервисов", STYLE_CAUSE, 115, 930, 190, 40),

        # 5. Personnel (bottom-center)
        cell("cat5", "Персонал", STYLE_CATEGORY, 480, 780, 120, 35),
        cell("c5_1", "IT-отдел: 3 человека&#xa;(нет DevOps/SRE)", STYLE_CAUSE, 400, 850, 170, 40),
        cell("c5_2", "Сопротивление изменениям&#xa;(20 admin + 15 медиков)", STYLE_CAUSE, 400, 900, 180, 40),
        cell("c5_3", "Нет опыта K8s/PostgreSQL&#xa;у текущей команды", STYLE_CAUSE, 590, 850, 180, 40),
        cell("c5_4", "Двойной учёт кассирами&#xa;(Excel + 1С привычка)", STYLE_CAUSE, 590, 900, 180, 40),
        cell("c5_5", "Найм новых сотрудников&#xa;займёт 3–6 месяцев", STYLE_CAUSE, 490, 960, 180, 40),

        # 6. Processes (bottom-right)
        cell("cat6", "Процессы", STYLE_CATEGORY, 870, 780, 120, 35),
        cell("c6_1", "100% ручные процессы&#xa;(нет автоматизации)", STYLE_CAUSE, 820, 850, 190, 40),
        cell("c6_2", "Нет rollback-плана&#xa;при сбое миграции", STYLE_CAUSE, 820, 900, 180, 40),
        cell("c6_3", "Big Bang vs поэтапная&#xa;миграция (риск выбора)", STYLE_CAUSE, 1030, 850, 190, 40),
        cell("c6_4", "Нет SLA / мониторинга&#xa;(не видно деградацию)", STYLE_CAUSE, 1030, 900, 180, 40),
        cell("c6_5", "Compliance (152-ФЗ)&#xa;при переносе PHI", STYLE_CAUSE, 920, 960, 180, 40),

        # Category bone connectors to spine (approximate positions)
        edge("b1", "cat1", "spine_h"),
        edge("b2", "cat2", "spine_h"),
        edge("b3", "cat3", "spine_h"),
        edge("b4", "cat4", "spine_h"),
        edge("b5", "cat5", "spine_h"),
        edge("b6", "cat6", "spine_h"),

        # Cause to category connectors
        edge("e1_1", "c1_1", "cat1"), edge("e1_2", "c1_2", "cat1"),
        edge("e1_3", "c1_3", "cat1"), edge("e1_4", "c1_4", "cat1"),
        edge("e1_5", "c1_5", "cat1"),
        edge("e2_1", "c2_1", "cat2"), edge("e2_2", "c2_2", "cat2"),
        edge("e2_3", "c2_3", "cat2"), edge("e2_4", "c2_4", "cat2"),
        edge("e2_5", "c2_5", "cat2"),
        edge("e3_1", "c3_1", "cat3"), edge("e3_2", "c3_2", "cat3"),
        edge("e3_3", "c3_3", "cat3"), edge("e3_4", "c3_4", "cat3"),
        edge("e3_5", "c3_5", "cat3"),
        edge("e4_1", "c4_1", "cat4"), edge("e4_2", "c4_2", "cat4"),
        edge("e4_3", "c4_3", "cat4"), edge("e4_4", "c4_4", "cat4"),
        edge("e4_5", "c4_5", "cat4"),
        edge("e5_1", "c5_1", "cat5"), edge("e5_2", "c5_2", "cat5"),
        edge("e5_3", "c5_3", "cat5"), edge("e5_4", "c5_4", "cat5"),
        edge("e5_5", "c5_5", "cat5"),
        edge("e6_1", "c6_1", "cat6"), edge("e6_2", "c6_2", "cat6"),
        edge("e6_3", "c6_3", "cat6"), edge("e6_4", "c6_4", "cat6"),
        edge("e6_5", "c6_5", "cat6"),

        # Legend
        cell("legend", "6 категорий × 5 причин = 30 потенциальных узких мест | Приоритеты: P0 (критич.) → P3 (низкий) — см. recommendations.md", "text;html=1;strokeColor=#666666;fillColor=#F5F5F5;align=left;fontSize=10;spacingLeft=8;", 80, 1020, 700, 30),
    ]

    # Fix spine - use proper edge from left to effect
    # Replace spine cells with a proper horizontal line using edge
    path = f"{BASE}/ishikawa-diagram.drawio"
    with open(path, "w", encoding="utf-8") as f:
        f.write(wrap(cells))
    print(f"Generated {path}")


if __name__ == "__main__":
    build()

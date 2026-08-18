#!/usr/bin/env python3
"""Generate DFD diagrams in draw.io format for Medicamente Task1."""

import os
from xml.sax.saxutils import escape

BASE = os.path.dirname(os.path.abspath(__file__))

# Styles
STYLE_ENTITY = "rounded=0;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;"
STYLE_PROCESS = "ellipse;whiteSpace=wrap;html=1;fillColor=#fff2cc;strokeColor=#d6b656;"
STYLE_STORE = "shape=partialRectangle;whiteSpace=wrap;html=1;left=0;right=0;fillColor=#f5f5f5;strokeColor=#666666;"
STYLE_STORE_ALT = "shape=partialRectangle;whiteSpace=wrap;html=1;bottom=0;top=0;fillColor=#f5f5f5;strokeColor=#666666;"
STYLE_CONTROL = "rounded=1;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;dashed=1;"
STYLE_EDGE = "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;"
STYLE_EDGE_DASHED = STYLE_EDGE + "dashed=1;strokeColor=#82b366;"


def cell(cid, value, style, x, y, w, h, parent="1", vertex=True):
    v = "1" if vertex else "0"
    return (
        f'        <mxCell id="{cid}" value="{escape(value)}" style="{style}" '
        f'vertex="{v}" parent="{parent}">\n'
        f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>\n'
        f"        </mxCell>"
    )


def edge(eid, source, target, label="", dashed=False, parent="1"):
    style = STYLE_EDGE_DASHED if dashed else STYLE_EDGE
    lbl = escape(label)
    return (
        f'        <mxCell id="{eid}" value="{lbl}" style="{style}" edge="1" '
        f'parent="{parent}" source="{source}" target="{target}">\n'
        f'          <mxGeometry relative="1" as="geometry"/>\n'
        f"        </mxCell>"
    )


def wrap_diagram(name, cells):
    return f"""<mxfile host="app.diagrams.net" modified="2026-08-18T00:00:00.000Z" agent="Task1-Generator" version="24.0.0">
  <diagram name="{escape(name)}" id="dfd-{escape(name)}">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1169" pageHeight="827" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
{chr(10).join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>"""


def write_diagram(path, name, cells):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(wrap_diagram(name, cells))


# ─── As-Is diagrams ───────────────────────────────────────────────

def dfd_01_as_is():
    cells = [
        cell("title", "DFD Level 1: Регистрация пациента (As-Is)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 300, 20, 500, 30),
        cell("e1", "Пациент", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "Сотрудник&#xa;ресепшена", STYLE_ENTITY, 40, 340, 120, 60),
        cell("p1", "1.0&#xa;Приём&#xa;анкеты", STYLE_PROCESS, 280, 190, 120, 80),
        cell("p2", "2.0&#xa;Регистрация&#xa;в системе", STYLE_PROCESS, 280, 340, 120, 80),
        cell("p3", "3.0&#xa;Сохранение&#xa;документов", STYLE_PROCESS, 280, 490, 120, 80),
        cell("d1", "D1: Excel&#xa;Patients", STYLE_STORE, 560, 180, 140, 60),
        cell("d2", "D2: Папка&#xa;Patient-FIO-BD", STYLE_STORE, 560, 340, 140, 60),
        cell("d3", "D3: Скан/PDF&#xa;документы", STYLE_STORE, 560, 490, 140, 60),
        edge("f1", "e1", "p1", "Анкета (ФИО, тел., e-mail, адрес, заболевания)"),
        edge("f2", "p1", "p2", "Данные пациента"),
        edge("f3", "p2", "d1", "Запись PII"),
        edge("f4", "e2", "p2", "Подтверждение регистрации"),
        edge("f5", "p2", "d2", "Создание папки"),
        edge("f6", "e2", "p3", "Скан документов"),
        edge("f7", "p3", "d3", "JPG/PDF (паспорт, полис)"),
        edge("f8", "d2", "p3", "Путь к папке"),
    ]
    write_diagram(f"{BASE}/as-is/01-patient-registration.drawio", "01-Registration-AsIs", cells)


def dfd_02_as_is():
    cells = [
        cell("title", "DFD Level 1: Запись на приём (As-Is)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 300, 20, 500, 30),
        cell("e1", "Пациент", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "Ресепшен", STYLE_ENTITY, 40, 360, 120, 60),
        cell("e3", "Врач", STYLE_ENTITY, 40, 520, 120, 60),
        cell("p1", "1.0&#xa;Запись&#xa;на приём", STYLE_PROCESS, 280, 200, 120, 80),
        cell("p2", "2.0&#xa;Обновление&#xa;журнала", STYLE_PROCESS, 280, 380, 120, 80),
        cell("p3", "3.0&#xa;Просмотр&#xa;расписания", STYLE_PROCESS, 280, 540, 120, 80),
        cell("d1", "D1: Excel&#xa;Patients", STYLE_STORE, 560, 160, 140, 60),
        cell("d2", "D2: Excel&#xa;Journal-Doctor-FIO", STYLE_STORE, 560, 380, 160, 60),
        edge("f1", "e1", "p1", "Запрос записи (ФИО, дата)"),
        edge("f2", "e2", "p1", "Данные записи"),
        edge("f3", "p1", "d1", "Проверка пациента"),
        edge("f4", "d1", "p1", "PII пациента"),
        edge("f5", "p1", "p2", "Данные записи"),
        edge("f6", "p2", "d2", "Запись (ФИО + дата + врач)"),
        edge("f7", "e3", "p3", "Запрос журнала"),
        edge("f8", "d2", "p3", "Журнал записей"),
        edge("f9", "p3", "e3", "Расписание"),
    ]
    write_diagram(f"{BASE}/as-is/02-appointment-booking.drawio", "02-Appointment-AsIs", cells)


def dfd_03_as_is():
    cells = [
        cell("title", "DFD Level 1: Приём оплаты (As-Is)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 300, 20, 500, 30),
        cell("e1", "Пациент", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "Кассир", STYLE_ENTITY, 40, 360, 120, 60),
        cell("e3", "ККМ", STYLE_ENTITY, 40, 520, 120, 60),
        cell("p1", "1.0&#xa;Приём&#xa;оплаты", STYLE_PROCESS, 280, 200, 120, 80),
        cell("p2", "2.0&#xa;Двойной&#xa;учёт", STYLE_PROCESS, 280, 380, 120, 80),
        cell("p3", "3.0&#xa;Фискализация&#xa;(ККM→1С)", STYLE_PROCESS, 280, 540, 120, 80),
        cell("d1", "D1: Excel&#xa;(кассир)", STYLE_STORE, 560, 200, 140, 60),
        cell("d2", "D2: 1С&#xa;Бухгалтерия", STYLE_STORE, 560, 380, 140, 60),
        cell("d3", "D3: ККМ&#xa;реестр", STYLE_STORE, 560, 540, 140, 60),
        edge("f1", "e1", "p1", "Оплата (нал/карта)"),
        edge("f2", "e2", "p1", "Сумма, услуга"),
        edge("f3", "p1", "p2", "Данные платежа"),
        edge("f4", "p2", "d1", "Запись в Excel"),
        edge("f5", "p2", "d2", "Запись в 1С"),
        edge("f6", "p1", "p3", "Данные чека"),
        edge("f7", "e3", "p3", "TCP/IP-OLE"),
        edge("f8", "p3", "d3", "Фискальные данные"),
        edge("f9", "p3", "d2", "Информация о поступлении"),
    ]
    write_diagram(f"{BASE}/as-is/03-payment-processing.drawio", "03-Payment-AsIs", cells)


def dfd_04_as_is():
    cells = [
        cell("title", "DFD Level 1: Ведение медицинской карты (As-Is)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 250, 20, 550, 30),
        cell("e1", "Врач", STYLE_ENTITY, 40, 260, 120, 60),
        cell("e2", "Ресепшен", STYLE_ENTITY, 40, 420, 120, 60),
        cell("p1", "1.0&#xa;Создание/&#xa;редактирование&#xa;мед. карты", STYLE_PROCESS, 280, 240, 130, 90),
        cell("p2", "2.0&#xa;Загрузка&#xa;сканов", STYLE_PROCESS, 280, 420, 130, 80),
        cell("d1", "D1: Папка&#xa;Patient-FIO-BD", STYLE_STORE, 560, 200, 150, 60),
        cell("d2", "D2: Файлы&#xa;мед. карты&#xa;(JPG/PDF/DOC)", STYLE_STORE, 560, 340, 150, 70),
        cell("d3", "D3: Excel&#xa;Journal-Doctor", STYLE_STORE, 560, 480, 150, 60),
        edge("f1", "e1", "p1", "Диагноз, назначения, PHI"),
        edge("f2", "p1", "d2", "Запись мед. данных"),
        edge("f3", "d2", "p1", "Чтение карты"),
        edge("f4", "d1", "p1", "Путь к папке"),
        edge("f5", "e2", "p2", "Скан документов"),
        edge("f6", "p2", "d1", "Сохранение в папку"),
        edge("f7", "e1", "d3", "Просмотр журнала"),
    ]
    write_diagram(f"{BASE}/as-is/04-medical-records.drawio", "04-MedRecords-AsIs", cells)


def dfd_05_as_is():
    cells = [
        cell("title", "DFD Level 1: Учёт результатов анализов (As-Is)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 250, 20, 550, 30),
        cell("e1", "Лаборатория", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "Ресепшен", STYLE_ENTITY, 40, 380, 120, 60),
        cell("e3", "Врач", STYLE_ENTITY, 40, 540, 120, 60),
        cell("p1", "1.0&#xa;Получение&#xa;результатов", STYLE_PROCESS, 280, 200, 120, 80),
        cell("p2", "2.0&#xa;Ручной ввод&#xa;в реестр", STYLE_PROCESS, 280, 380, 120, 80),
        cell("p3", "3.0&#xa;Привязка&#xa;к пациенту", STYLE_PROCESS, 280, 540, 120, 80),
        cell("d1", "D1: Excel&#xa;RegistryByDate", STYLE_STORE, 560, 200, 150, 60),
        cell("d2", "D2: Папка&#xa;Patient-FIO-BD", STYLE_STORE, 560, 380, 150, 60),
        cell("d3", "D3: Excel&#xa;Patients", STYLE_STORE, 560, 540, 150, 60),
        edge("f1", "e1", "p1", "Результаты (бумага/e-mail)"),
        edge("f2", "p1", "p2", "Данные анализов (PHI)"),
        edge("f3", "e2", "p2", "Ввод в Excel"),
        edge("f4", "p2", "d1", "Запись по дате"),
        edge("f5", "p2", "p3", "Результаты + ФИО"),
        edge("f6", "p3", "d2", "Копия в папку пациента"),
        edge("f7", "d3", "p3", "PII для привязки"),
        edge("f8", "d1", "e3", "Просмотр (все пациенты)"),
    ]
    write_diagram(f"{BASE}/as-is/05-lab-results.drawio", "05-LabResults-AsIs", cells)


def dfd_06_as_is():
    cells = [
        cell("title", "DFD Level 1: Учёт ТМЦ (As-Is)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 300, 20, 500, 30),
        cell("e1", "Сотрудник&#xa;склада", STYLE_ENTITY, 40, 260, 120, 60),
        cell("e2", "1С&#xa;Бухгалтерия", STYLE_ENTITY, 40, 420, 120, 60),
        cell("p1", "1.0&#xa;Учёт&#xa;поступления", STYLE_PROCESS, 280, 200, 120, 80),
        cell("p2", "2.0&#xa;Учёт&#xa;расхода", STYLE_PROCESS, 280, 360, 120, 80),
        cell("p3", "3.0&#xa;Синхронизация&#xa;с бухгалтерией", STYLE_PROCESS, 280, 520, 120, 80),
        cell("d1", "D1: 1С&#xa;Торговля и склад", STYLE_STORE, 560, 260, 150, 60),
        cell("d2", "D2: 1С&#xa;Бухгалтерия", STYLE_STORE, 560, 420, 150, 60),
        edge("f1", "e1", "p1", "Накладная, кол-во"),
        edge("f2", "p1", "d1", "Запись поступления"),
        edge("f3", "e1", "p2", "Списание ТМЦ"),
        edge("f4", "p2", "d1", "Запись расхода"),
        edge("f5", "d1", "p3", "Движение ТМЦ"),
        edge("f6", "p3", "d2", "OLE обмен"),
        edge("f7", "d2", "e2", "Фин. проводки"),
    ]
    write_diagram(f"{BASE}/as-is/06-inventory-management.drawio", "06-Inventory-AsIs", cells)


def dfd_07_as_is():
    cells = [
        cell("title", "DFD Level 1: Бухгалтерия и кадры (As-Is)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 280, 20, 520, 30),
        cell("e1", "Бухгалтер", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "Кассир", STYLE_ENTITY, 40, 360, 120, 60),
        cell("e3", "HR /&#xa;Сотрудник", STYLE_ENTITY, 40, 520, 120, 60),
        cell("p1", "1.0&#xa;Обработка&#xa;платежей", STYLE_PROCESS, 280, 200, 120, 80),
        cell("p2", "2.0&#xa;Кадровый&#xa;учёт", STYLE_PROCESS, 280, 380, 120, 80),
        cell("p3", "3.0&#xa;Налоговая&#xa;отчётность", STYLE_PROCESS, 280, 540, 120, 80),
        cell("d1", "D1: 1С&#xa;Бухгалтерия", STYLE_STORE, 560, 200, 150, 60),
        cell("d2", "D2: AD&#xa;(учётные записи)", STYLE_STORE, 560, 380, 150, 60),
        cell("d3", "D3: Exchange&#xa;Mail", STYLE_STORE, 560, 540, 150, 60),
        edge("f1", "e2", "p1", "Данные оплат"),
        edge("f2", "p1", "d1", "Проводки"),
        edge("f3", "e1", "p1", "Верификация"),
        edge("f4", "e3", "p2", "Кадровые данные (PII)"),
        edge("f5", "p2", "d1", "Зарплата, табель"),
        edge("f6", "p2", "d2", "Учётная запись"),
        edge("f7", "e1", "p3", "Формирование отчётов"),
        edge("f8", "p3", "d1", "Налоговые декларации"),
        edge("f9", "d3", "e1", "Переписка (PII)"),
    ]
    write_diagram(f"{BASE}/as-is/07-accounting-hr.drawio", "07-Accounting-AsIs", cells)


# ─── To-Be diagrams (with security controls) ────────────────────

def dfd_01_to_be():
    cells = [
        cell("title", "DFD Level 1: Регистрация пациента (To-Be + Security)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 250, 20, 550, 30),
        cell("e1", "Пациент", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "Ресепшен", STYLE_ENTITY, 40, 380, 120, 60),
        cell("p1", "1.0&#xa;Приём&#xa;анкеты", STYLE_PROCESS, 260, 190, 110, 80),
        cell("p2", "2.0&#xa;Регистрация&#xa;(CRM API)", STYLE_PROCESS, 260, 350, 110, 80),
        cell("c1", "TLS 1.3&#xa;+ Consent", STYLE_CONTROL, 400, 190, 110, 50),
        cell("c2", "RBAC&#xa;(Keycloak)", STYLE_CONTROL, 400, 350, 110, 50),
        cell("c3", "AES-256&#xa;Encrypt", STYLE_CONTROL, 400, 490, 110, 50),
        cell("c4", "Audit Log&#xa;(Elastic)", STYLE_CONTROL, 400, 610, 110, 50),
        cell("d1", "D1: PostgreSQL&#xa;patients_db&#xa;[tag.type.pii]", STYLE_STORE, 580, 180, 160, 70),
        cell("d2", "D2: Object Storage&#xa;[tag.type.pii/phi]", STYLE_STORE, 580, 350, 160, 70),
        cell("d3", "D3: OpenMetadata&#xa;(tags + lineage)", STYLE_STORE, 580, 520, 160, 70),
        edge("f1", "e1", "p1", "Анкета (минимум PII)"),
        edge("f2", "p1", "p2", "Данные + consent_id"),
        edge("f3", "p2", "d1", "Encrypted PII"),
        edge("f4", "p2", "d2", "Encrypted docs"),
        edge("f5", "p2", "d3", "Tags + lineage", dashed=True),
        edge("f6", "p2", "c4", "Audit event", dashed=True),
        edge("f7", "e2", "p2", "Auth via Keycloak"),
    ]
    write_diagram(f"{BASE}/to-be/01-patient-registration.drawio", "01-Registration-ToBe", cells)


def dfd_02_to_be():
    cells = [
        cell("title", "DFD Level 1: Запись на приём (To-Be + Security)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 250, 20, 550, 30),
        cell("e1", "Пациент&#xa;(портал)", STYLE_ENTITY, 40, 180, 120, 60),
        cell("e2", "Ресепшен", STYLE_ENTITY, 40, 340, 120, 60),
        cell("e3", "Врач", STYLE_ENTITY, 40, 500, 120, 60),
        cell("p1", "1.0&#xa;Запись&#xa;(Scheduling API)", STYLE_PROCESS, 260, 200, 120, 80),
        cell("c1", "TLS + JWT", STYLE_CONTROL, 420, 180, 100, 50),
        cell("c2", "ABAC (OPA)&#xa;врач→свои", STYLE_CONTROL, 420, 320, 110, 50),
        cell("c3", "Audit Log", STYLE_CONTROL, 420, 460, 100, 50),
        cell("d1", "D1: scheduling_db&#xa;[tag.domain.scheduling]", STYLE_STORE, 580, 180, 170, 60),
        cell("d2", "D2: patients_db&#xa;[tag.type.pii]", STYLE_STORE, 580, 320, 170, 60),
        cell("d3", "D3: Notification&#xa;Service", STYLE_STORE, 580, 460, 170, 60),
        edge("f1", "e1", "p1", "Запрос (patient_token)"),
        edge("f2", "e2", "p1", "Запись от ресепшена"),
        edge("f3", "p1", "d1", "Encrypted booking"),
        edge("f4", "d2", "p1", "PII (masked)", dashed=True),
        edge("f5", "p1", "d3", "Напоминание за 1 день"),
        edge("f6", "e3", "d1", "ABAC: свои записи"),
        edge("f7", "p1", "c3", "Audit", dashed=True),
    ]
    write_diagram(f"{BASE}/to-be/02-appointment-booking.drawio", "02-Appointment-ToBe", cells)


def dfd_03_to_be():
    cells = [
        cell("title", "DFD Level 1: Приём оплаты (To-Be + Security)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 250, 20, 550, 30),
        cell("e1", "Пациент", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "Кассир", STYLE_ENTITY, 40, 380, 120, 60),
        cell("p1", "1.0&#xa;Payment&#xa;Gateway", STYLE_PROCESS, 260, 200, 120, 80),
        cell("p2", "2.0&#xa;Billing&#xa;Service", STYLE_PROCESS, 260, 380, 120, 80),
        cell("c1", "PCI DSS&#xa;TLS 1.3", STYLE_CONTROL, 420, 190, 100, 50),
        cell("c2", "SoD + RBAC", STYLE_CONTROL, 420, 340, 100, 50),
        cell("c3", "Audit Log", STYLE_CONTROL, 420, 490, 100, 50),
        cell("d1", "D1: billing_db&#xa;[tag.type.financial]", STYLE_STORE, 580, 190, 170, 60),
        cell("d2", "D2: 1С (sync)&#xa;encrypted", STYLE_STORE, 580, 350, 170, 60),
        cell("d3", "D3: Payment&#xa;Provider", STYLE_STORE, 580, 500, 170, 60),
        edge("f1", "e1", "p1", "Оплата (tokenized)"),
        edge("f2", "e2", "p2", "Подтверждение"),
        edge("f3", "p1", "d3", "TLS: транзакция"),
        edge("f4", "p1", "p2", "Payment ref (no PAN)"),
        edge("f5", "p2", "d1", "Encrypted record"),
        edge("f6", "p2", "d2", "Sync (TLS)"),
        edge("f7", "p2", "c3", "Audit", dashed=True),
    ]
    write_diagram(f"{BASE}/to-be/03-payment-processing.drawio", "03-Payment-ToBe", cells)


def dfd_04_to_be():
    cells = [
        cell("title", "DFD Level 1: Медицинская карта (To-Be + Security)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 230, 20, 580, 30),
        cell("e1", "Врач", STYLE_ENTITY, 40, 260, 120, 60),
        cell("p1", "1.0&#xa;Medical Records&#xa;API", STYLE_PROCESS, 260, 250, 130, 80),
        cell("c1", "ABAC (OPA)&#xa;лечащий врач", STYLE_CONTROL, 430, 200, 120, 50),
        cell("c2", "AES-256&#xa;Encrypt", STYLE_CONTROL, 430, 310, 120, 50),
        cell("c3", "Audit Log&#xa;(каждый доступ)", STYLE_CONTROL, 430, 420, 120, 50),
        cell("c4", "Versioning", STYLE_CONTROL, 430, 530, 120, 50),
        cell("d1", "D1: medical_records_db&#xa;[tag.type.phi]", STYLE_STORE, 590, 230, 180, 70),
        cell("d2", "D2: Object Storage&#xa;encrypted scans", STYLE_STORE, 590, 380, 180, 70),
        cell("d3", "D3: OpenMetadata&#xa;lineage", STYLE_STORE, 590, 530, 180, 70),
        edge("f1", "e1", "p1", "PHI (auth JWT)"),
        edge("f2", "p1", "d1", "Encrypted PHI"),
        edge("f3", "p1", "d2", "Encrypted files"),
        edge("f4", "p1", "c3", "Audit event", dashed=True),
        edge("f5", "p1", "d3", "Lineage update", dashed=True),
        edge("f6", "d1", "p1", "Read (ABAC check)"),
    ]
    write_diagram(f"{BASE}/to-be/04-medical-records.drawio", "04-MedRecords-ToBe", cells)


def dfd_05_to_be():
    cells = [
        cell("title", "DFD Level 1: Результаты анализов (To-Be + Security)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 230, 20, 580, 30),
        cell("e1", "Лаборатория&#xa;(API)", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "Врач", STYLE_ENTITY, 40, 380, 120, 60),
        cell("e3", "Пациент&#xa;(ЛК)", STYLE_ENTITY, 40, 540, 120, 60),
        cell("p1", "1.0&#xa;Lab Integration&#xa;API", STYLE_PROCESS, 260, 200, 130, 80),
        cell("p2", "2.0&#xa;Results&#xa;Service", STYLE_PROCESS, 260, 400, 130, 80),
        cell("c1", "API Gateway&#xa;+ mTLS", STYLE_CONTROL, 430, 190, 120, 50),
        cell("c2", "Field-level ACL&#xa;+ masking", STYLE_CONTROL, 430, 340, 120, 50),
        cell("c3", "Tenant isolation&#xa;(patient_id)", STYLE_CONTROL, 430, 490, 120, 50),
        cell("d1", "D1: lab_db&#xa;[tag.type.phi]", STYLE_STORE, 590, 200, 170, 60),
        cell("d2", "D2: medical_records_db", STYLE_STORE, 590, 380, 170, 60),
        edge("f1", "e1", "p1", "Results (API, masked)"),
        edge("f2", "p1", "d1", "Encrypted PHI"),
        edge("f3", "p1", "p2", "Lab result + tags"),
        edge("f4", "p2", "d2", "Link to patient"),
        edge("f5", "e2", "p2", "View (ABAC)"),
        edge("f6", "e3", "p2", "Own data only (RLS)"),
    ]
    write_diagram(f"{BASE}/to-be/05-lab-results.drawio", "05-LabResults-ToBe", cells)


def dfd_06_to_be():
    cells = [
        cell("title", "DFD Level 1: Учёт ТМЦ (To-Be + Security)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 280, 20, 520, 30),
        cell("e1", "Склад", STYLE_ENTITY, 40, 260, 120, 60),
        cell("p1", "1.0&#xa;Inventory&#xa;Service", STYLE_PROCESS, 260, 250, 120, 80),
        cell("c1", "RBAC&#xa;(Keycloak)", STYLE_CONTROL, 420, 240, 110, 50),
        cell("c2", "Audit Log", STYLE_CONTROL, 420, 370, 110, 50),
        cell("d1", "D1: inventory_db&#xa;[tag.domain.inventory]", STYLE_STORE, 580, 230, 170, 60),
        cell("d2", "D2: 1С sync&#xa;(TLS)", STYLE_STORE, 580, 380, 170, 60),
        edge("f1", "e1", "p1", "Auth + операция"),
        edge("f2", "p1", "d1", "Record"),
        edge("f3", "p1", "d2", "Sync (TLS)"),
        edge("f4", "p1", "c2", "Audit", dashed=True),
    ]
    write_diagram(f"{BASE}/to-be/06-inventory-management.drawio", "06-Inventory-ToBe", cells)


def dfd_07_to_be():
    cells = [
        cell("title", "DFD Level 1: Бухгалтерия и кадры (To-Be + Security)", "text;html=1;strokeColor=none;fillColor=none;align=center;fontStyle=1;fontSize=14;", 230, 20, 580, 30),
        cell("e1", "Бухгалтер", STYLE_ENTITY, 40, 200, 120, 60),
        cell("e2", "HR", STYLE_ENTITY, 40, 380, 120, 60),
        cell("p1", "1.0&#xa;Accounting&#xa;Service", STYLE_PROCESS, 260, 200, 120, 80),
        cell("p2", "2.0&#xa;HR Service", STYLE_PROCESS, 260, 380, 120, 80),
        cell("c1", "RBAC&#xa;(role split)", STYLE_CONTROL, 420, 200, 110, 50),
        cell("c2", "Encrypt PII", STYLE_CONTROL, 420, 340, 110, 50),
        cell("c3", "DLP (Exchange)", STYLE_CONTROL, 420, 480, 110, 50),
        cell("c4", "Audit Log", STYLE_CONTROL, 420, 600, 110, 50),
        cell("d1", "D1: billing_db", STYLE_STORE, 580, 190, 160, 60),
        cell("d2", "D2: hr_db&#xa;[tag.type.pii]", STYLE_STORE, 580, 350, 160, 60),
        cell("d3", "D3: 1С (encrypted sync)", STYLE_STORE, 580, 510, 160, 60),
        edge("f1", "e1", "p1", "Auth (accountant role)"),
        edge("f2", "e2", "p2", "Auth (HR role)"),
        edge("f3", "p1", "d1", "Financial records"),
        edge("f4", "p2", "d2", "Encrypted HR PII"),
        edge("f5", "p1", "d3", "Sync TLS"),
        edge("f6", "p2", "c4", "Audit", dashed=True),
    ]
    write_diagram(f"{BASE}/to-be/07-accounting-hr.drawio", "07-Accounting-ToBe", cells)


if __name__ == "__main__":
    dfd_01_as_is()
    dfd_02_as_is()
    dfd_03_as_is()
    dfd_04_as_is()
    dfd_05_as_is()
    dfd_06_as_is()
    dfd_07_as_is()
    dfd_01_to_be()
    dfd_02_to_be()
    dfd_03_to_be()
    dfd_04_to_be()
    dfd_05_to_be()
    dfd_06_to_be()
    dfd_07_to_be()
    print("Generated 14 DFD diagrams.")

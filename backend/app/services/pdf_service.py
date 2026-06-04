import os
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle
from datetime import datetime


def generar_acta_qc(checklist_qc, equipo=None) -> str:
    folder = "uploads/actas_qc"
    os.makedirs(folder, exist_ok=True)
    filename = f"acta_qc_{checklist_qc.id}_{checklist_qc.num_serie or 'SN'}.pdf"
    path = os.path.join(folder, filename)

    hostname = getattr(equipo, "hostname", None) if equipo else "N/A"
    tecnico = checklist_qc.tecnico_qc or "N/A"

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    pdf.setTitle(f"ACTA_QC_{checklist_qc.num_serie}")
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(30 * mm, height - 30 * mm, "Acta de Control de Calidad")
    pdf.setFont("Helvetica", 10)
    pdf.drawString(30 * mm, height - 40 * mm, f"ID QC: {checklist_qc.id}")
    pdf.drawString(30 * mm, height - 47 * mm, f"N° Serie: {checklist_qc.num_serie or 'N/A'}")
    pdf.drawString(30 * mm, height - 54 * mm, f"Hostname: {hostname or 'N/A'}")
    pdf.drawString(30 * mm, height - 61 * mm, f"Técnico QC: {tecnico}")
    pdf.drawString(30 * mm, height - 68 * mm, f"Resultado: {checklist_qc.resultado}")
    pdf.drawString(30 * mm, height - 75 * mm, f"Observaciones: {checklist_qc.observaciones or 'Ninguna'}")

    checks = [
        ("Hardware", [checklist_qc.chasis_ok, checklist_qc.puertos_ok, checklist_qc.pantalla_ok]),
        ("Software", [checklist_qc.so_ok, checklist_qc.hostname_ok, checklist_qc.drivers_ok]),
        ("Red", [checklist_qc.red_ok, checklist_qc.ip_ok, checklist_qc.dns_ok]),
        ("Seguridad", [checklist_qc.antivirus_ok, checklist_qc.backup_ok, checklist_qc.bitlocker_ok]),
        ("Empaque", [checklist_qc.cargador_ok, checklist_qc.accesorios_ok, checklist_qc.caja_sellada_ok]),
    ]
    y = height - 90 * mm
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(30 * mm, y, "Resumen de verificaciones:")
    y -= 6 * mm
    pdf.setFont("Helvetica", 9)
    for categoria, items in checks:
        ok_count = sum(1 for i in items if i)
        pdf.drawString(35 * mm, y, f"{categoria}: {ok_count}/{len(items)} OK")
        y -= 5 * mm

    pdf.line(30 * mm, y - 2 * mm, width - 30 * mm, y - 2 * mm)
    pdf.drawString(30 * mm, y - 10 * mm, "Firma técnico:")
    pdf.line(30 * mm, y - 17 * mm, 110 * mm, y - 17 * mm)

    pdf.showPage()
    pdf.save()

    buffer.seek(0)
    with open(path, "wb") as out_file:
        out_file.write(buffer.read())

    return path


def generar_acta_pdf(acta) -> str:
    folder = "uploads/actas"
    os.makedirs(folder, exist_ok=True)
    tipo_label = "Recepcion" if acta.tipo == "recepcion" else "Entrega"
    filename = f"acta_{tipo_label}_{acta.id_req}_{acta.id}.pdf"
    path = os.path.join(folder, filename)

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    pdf.setTitle(f"ACTA_{acta.id_req}")
    pdf.setFont("Helvetica-Bold", 20)
    pdf.setFillColor(colors.HexColor("#1F2937"))
    pdf.drawString(30 * mm, height - 30 * mm, f"ACTA DE {tipo_label.upper()}")

    pdf.setFont("Helvetica", 10)
    pdf.setFillColor(colors.HexColor("#4B5563"))
    pdf.drawString(30 * mm, height - 40 * mm, f"Proyecto: {acta.id_req}")
    pdf.drawString(30 * mm, height - 47 * mm, f"Fecha: {acta.fecha.strftime('%d/%m/%Y %H:%M') if acta.fecha else datetime.now().strftime('%d/%m/%Y')}")
    pdf.drawString(30 * mm, height - 54 * mm, f"Firmante: {acta.firmante_nombre}")
    pdf.drawString(30 * mm, height - 61 * mm, f"Cargo: {acta.firmante_cargo}")
    pdf.drawString(30 * mm, height - 68 * mm, f"Cantidad equipos: {acta.cantidad_equipos}")

    info = [
        ["Observaciones:", acta.observaciones or "Ninguna"],
    ]
    table = Table(info, colWidths=[40 * mm, 110 * mm])
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#9CA3AF")),
    ]))
    table.wrapOn(pdf, width, height)
    table.drawOn(pdf, 30 * mm, height - 100 * mm)

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(30 * mm, height - 120 * mm, "Firma:")
    pdf.line(30 * mm, height - 125 * mm, 120 * mm, height - 125 * mm)

    pdf.setFont("Helvetica", 8)
    pdf.setFillColor(colors.HexColor("#6B7280"))
    pdf.drawString(30 * mm, 20 * mm, "Documento generado por SIGAD OS")

    pdf.showPage()
    pdf.save()

    buffer.seek(0)
    with open(path, "wb") as out_file:
        out_file.write(buffer.read())

    return path

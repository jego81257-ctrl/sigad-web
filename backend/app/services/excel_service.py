import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime


def generar_excel_lote(equipos, lote_id: str) -> io.BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = f"Lote {lote_id}"
    ws.sheet_view.showGridLines = True

    fill_header = PatternFill(start_color="1E3A5F", end_color="1E3A5F", fill_type="solid")
    fill_title = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    fill_ok = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
    fill_fail = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")

    font_title = Font(name="Segoe UI", size=14, bold=True, color="FFFFFF")
    font_sub = Font(name="Segoe UI", size=10, italic=True, color="CBD5E1")
    font_header = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    font_body = Font(name="Segoe UI", size=10, color="1E293B")
    font_ok = Font(name="Segoe UI", size=10, bold=True, color="166534")
    font_fail = Font(name="Segoe UI", size=10, bold=True, color="991B1B")
    font_pending = Font(name="Segoe UI", size=10, color="92400E")

    thin = Border(
        left=Side(style="thin", color="E2E8F0"),
        right=Side(style="thin", color="E2E8F0"),
        top=Side(style="thin", color="E2E8F0"),
        bottom=Side(style="thin", color="E2E8F0"),
    )

    ws.merge_cells("A1:H1")
    ws["A1"] = "SISTEMA SIGAD OS — REPORTE DE TRAZABILIDAD Y CONTROL DE LOTE"
    ws["A1"].font = font_title
    ws["A1"].fill = fill_title
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 32

    ws.merge_cells("A2:H2")
    ws["A2"] = f"Lote: {lote_id}   |   Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}   |   Total equipos: {len(equipos)}"
    ws["A2"].font = font_sub
    ws["A2"].fill = fill_title
    ws["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 20

    headers = ["N° ÍTEM", "N° SERIE", "HOSTNAME", "MAC ADDRESS", "TÉCNICO", "ESTADO CLONADO", "QC VISUAL", "EMPACADO"]
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col_idx, value=h)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin
    ws.row_dimensions[4].height = 24

    col_map = ["num_item", "num_serie", "hostname", "mac_address", "tecnico", "estado_clonado", "qc_visual", "empacado"]
    for row_idx, eq in enumerate(equipos, 5):
        ws.row_dimensions[row_idx].height = 20
        is_zebra = (row_idx % 2 == 0)

        for col_idx, attr in enumerate(col_map, 1):
            val = getattr(eq, attr, "") or "—"
            cell = ws.cell(row=row_idx, column=col_idx, value=str(val))
            cell.border = thin

            if val in ("OK", "✓ JEG", "✓ CR") or str(val).startswith("✓"):
                cell.font = font_ok
                cell.fill = fill_ok
            elif val in ("Fallido", "Rechazado"):
                cell.font = font_fail
                cell.fill = fill_fail
            elif val == "Pendiente":
                cell.font = font_pending
                cell.fill = fill_zebra if is_zebra else PatternFill()
            else:
                cell.font = font_body
                cell.fill = fill_zebra if is_zebra else PatternFill()

            cell.alignment = Alignment(
                horizontal="center" if col_idx in (1, 6, 7, 8) else "left",
                vertical="center"
            )

    summary_row = len(equipos) + 6
    ws.row_dimensions[summary_row].height = 22
    ws.merge_cells(f"A{summary_row}:D{summary_row}")
    ok_count = sum(1 for e in equipos if getattr(e, "estado_clonado", "") == "OK")
    fail_count = sum(1 for e in equipos if getattr(e, "estado_clonado", "") == "Fallido")
    ws[f"A{summary_row}"] = f"RESUMEN: Total={len(equipos)}  |  Clonados OK={ok_count}  |  Fallidos={fail_count}  |  Pendientes={len(equipos)-ok_count-fail_count}"
    ws[f"A{summary_row}"].font = Font(name="Segoe UI", size=10, bold=True, color="1E3A5F")
    ws[f"A{summary_row}"].alignment = Alignment(horizontal="left", vertical="center")

    col_widths = [8, 16, 18, 20, 18, 18, 18, 18]
    for i, width in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def generar_reporte_excel(data: dict) -> io.BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte"
    titulo = data.get("titulo", "Reporte SIGAD")
    rows = data.get("rows", [])

    ws["A1"] = titulo
    ws["A1"].font = Font(name="Segoe UI", size=14, bold=True)

    if rows:
        headers = list(rows[0].keys())
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=h.replace("_", " ").title())
            cell.font = Font(bold=True)
        for r_idx, row in enumerate(rows, 4):
            for c_idx, h in enumerate(headers, 1):
                val = row.get(h, "")
                ws.cell(row=r_idx, column=c_idx, value=str(val) if val is not None else "")

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output

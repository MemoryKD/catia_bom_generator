"""Excel BOM 导出"""
from datetime import datetime
from typing import List

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from src.models import BomItem

COLUMNS = [
    ("序号", 8),
    ("层级", 8),
    ("零件编号", 20),
    ("零件名称", 30),
    ("版本号", 10),
    ("数量", 10),
    ("类型", 12),
    ("备注", 20),
]

HEADER_FONT = Font(bold=True, size=11)
TITLE_FONT = Font(bold=True, size=14)
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


class ExcelExporter:
    """将 BOM 数据导出为 Excel 文件"""

    def export(self, bom_items: List[BomItem], output_path: str, source_file: str = ""):
        """导出 BOM 到 Excel 文件"""
        wb = Workbook()
        try:
            ws = wb.active
            ws.title = "BOM"

            self._write_title(ws, source_file)
            self._write_headers(ws)
            self._write_data(ws, bom_items)
            self._apply_styles(ws)

            wb.save(output_path)
        finally:
            wb.close()

    def _write_title(self, ws, source_file: str):
        """写入标题行"""
        last_col = get_column_letter(len(COLUMNS))
        ws.merge_cells(f"A1:{last_col}1")
        title_cell = ws.cell(1, 1, "BOM 物料清单")
        title_cell.font = TITLE_FONT
        title_cell.alignment = Alignment(horizontal="center")

        date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        ws.merge_cells(f"A2:{last_col}2")
        ws.cell(2, 1, f"源文件: {source_file}    生成日期: {date_str}")

    def _write_headers(self, ws):
        """写入列标题"""
        for col_idx, (name, _) in enumerate(COLUMNS, 1):
            cell = ws.cell(3, col_idx, name)
            cell.font = HEADER_FONT
            cell.alignment = Alignment(horizontal="center")

    def _write_data(self, ws, bom_items: List[BomItem]):
        """写入数据行"""
        for row_idx, item in enumerate(bom_items, 4):
            ws.cell(row_idx, 1, row_idx - 3)
            ws.cell(row_idx, 2, item.level)
            ws.cell(row_idx, 3, item.part_number)
            indent = "  " * item.level
            ws.cell(row_idx, 4, f"{indent}{item.part_name}")
            ws.cell(row_idx, 5, item.revision)
            ws.cell(row_idx, 6, item.quantity)
            ws.cell(row_idx, 7, item.item_type)
            ws.cell(row_idx, 8, item.remark)

    def _apply_styles(self, ws):
        """应用样式：列宽、边框"""
        for col_idx, (_, width) in enumerate(COLUMNS, 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = width

        for row in ws.iter_rows(min_row=3, max_row=ws.max_row, min_col=1, max_col=len(COLUMNS)):
            for cell in row:
                cell.border = THIN_BORDER

"""Excel 导出器测试"""
import pytest
import os
from openpyxl import load_workbook
from src.models import BomItem
from src.bom_builder import BomBuilder
from src.excel_exporter import ExcelExporter


class TestExcelExporter:
    def _get_sample_data(self):
        """创建测试数据"""
        items = [
            BomItem(level=0, part_number="ASM-001", part_name="总装配体", revision="A", quantity=1, item_type="Product"),
            BomItem(level=1, part_number="SUB-001", part_name="子装配体1", revision="B", quantity=1, item_type="Product"),
            BomItem(level=2, part_number="PRT-001", part_name="连接板", revision="C", quantity=2, item_type="Part"),
            BomItem(level=2, part_number="PRT-002", part_name="螺栓 M8x30", revision="A", quantity=4, item_type="Part", remark="标准件"),
        ]
        builder = BomBuilder()
        return builder.build(items)

    def test_export_creates_file(self, tmp_path):
        """测试导出是否创建文件"""
        data = self._get_sample_data()
        output_path = str(tmp_path / "test_bom.xlsx")

        exporter = ExcelExporter()
        exporter.export(data, output_path, source_file="test.CATProduct")

        assert os.path.exists(output_path)

    def test_export_header_row(self, tmp_path):
        """测试表头行"""
        data = self._get_sample_data()
        output_path = str(tmp_path / "test_bom.xlsx")

        exporter = ExcelExporter()
        exporter.export(data, output_path, source_file="test.CATProduct")

        wb = load_workbook(output_path)
        ws = wb.active

        assert ws.cell(1, 1).value == "BOM 物料清单"
        assert "test.CATProduct" in str(ws.cell(2, 1).value)
        headers = [ws.cell(3, col).value for col in range(1, 9)]
        assert "序号" in headers
        assert "零件编号" in headers
        assert "零件名称" in headers
        assert "数量" in headers

        wb.close()

    def test_export_data_rows(self, tmp_path):
        """测试数据行"""
        data = self._get_sample_data()
        output_path = str(tmp_path / "test_bom.xlsx")

        exporter = ExcelExporter()
        exporter.export(data, output_path, source_file="test.CATProduct")

        wb = load_workbook(output_path)
        ws = wb.active

        assert ws.cell(4, 1).value == 1
        assert ws.cell(4, 3).value == "ASM-001"

        for row in range(4, ws.max_row + 1):
            if ws.cell(row, 3).value == "PRT-001":
                assert ws.cell(row, 6).value == 2
                break

        wb.close()

    def test_export_indentation(self, tmp_path):
        """测试层级缩进"""
        data = self._get_sample_data()
        output_path = str(tmp_path / "test_bom.xlsx")

        exporter = ExcelExporter()
        exporter.export(data, output_path, source_file="test.CATProduct")

        wb = load_workbook(output_path)
        ws = wb.active

        name_col = 4
        assert "总装配体" in str(ws.cell(4, name_col).value)
        assert "  子装配体1" in str(ws.cell(5, name_col).value)
        assert "    连接板" in str(ws.cell(6, name_col).value)

        wb.close()

    def test_export_empty_list(self, tmp_path):
        """测试空 BOM 列表导出"""
        output_path = str(tmp_path / "empty_bom.xlsx")

        exporter = ExcelExporter()
        exporter.export([], output_path, source_file="empty.CATProduct")

        assert os.path.exists(output_path)

        wb = load_workbook(output_path)
        ws = wb.active

        assert ws.cell(1, 1).value == "BOM 物料清单"
        assert ws.cell(3, 1).value == "序号"
        assert ws.max_row == 3

        wb.close()

"""集成测试：验证完整流程（使用 mock）"""
import pytest
import os
from unittest.mock import MagicMock, PropertyMock
from openpyxl import load_workbook

from src.models import BomItem
from src.assembly_traverser import AssemblyTraverser
from src.bom_builder import BomBuilder
from src.excel_exporter import ExcelExporter


def make_mock_product(name, part_number, revision, children=None):
    """创建模拟的 CATIA Product 对象"""
    product = MagicMock()
    product.Name = name
    product.PartNumber = part_number
    product.Revision = revision
    if children is None:
        children = []
    type(product.Products).Count = PropertyMock(return_value=len(children))
    product.Products.Item.side_effect = lambda idx: children[idx - 1]
    return product


class TestIntegration:
    def test_full_pipeline(self, tmp_path):
        """测试完整流程：遍历 -> 构建 -> 导出"""
        # 1. 构建模拟装配体
        child1 = make_mock_product("连接板", "PRT-001", "A", children=[])
        child2 = make_mock_product("螺栓", "PRT-002", "B", children=[])
        child3 = make_mock_product("连接板", "PRT-001", "A", children=[])  # 重复
        sub = make_mock_product("子装配", "SUB-001", "C", children=[child1, child2])
        root = make_mock_product("总装配", "ASM-001", "A", children=[sub, child3])

        # 2. 遍历
        traverser = AssemblyTraverser()
        raw_items = traverser.traverse(root)
        assert len(raw_items) == 5  # 根 + 子装配 + 连接板 + 螺栓 + 连接板(重复)

        # 3. 构建 BOM
        builder = BomBuilder()
        bom_items = builder.build(raw_items)
        assert len(bom_items) == 4  # ASM-001, SUB-001, PRT-001, PRT-002

        # 验证 PRT-001 数量合并为 2
        prt_001 = [item for item in bom_items if item.part_number == "PRT-001"][0]
        assert prt_001.quantity == 2

        # 4. 导出 Excel
        output_path = str(tmp_path / "integration_bom.xlsx")
        exporter = ExcelExporter()
        exporter.export(bom_items, output_path, source_file="test.CATProduct")

        # 5. 验证 Excel 内容
        assert os.path.exists(output_path)
        wb = load_workbook(output_path)
        ws = wb.active
        assert ws.max_row >= 5  # 标题 + 文件信息 + 表头 + 至少 4 行数据
        wb.close()

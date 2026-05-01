"""BOM 数据模型测试"""
import pytest
from src.models import BomItem


class TestBomItem:
    def test_create_bom_item(self):
        """测试创建 BOM 条目"""
        item = BomItem(
            level=0,
            part_number="ASM-001",
            part_name="总装配体",
            revision="A",
            quantity=1,
            item_type="Product",
            remark=""
        )
        assert item.level == 0
        assert item.part_number == "ASM-001"
        assert item.part_name == "总装配体"
        assert item.revision == "A"
        assert item.quantity == 1
        assert item.item_type == "Product"
        assert item.remark == ""

    def test_bom_item_defaults(self):
        """测试默认值"""
        item = BomItem(
            level=1,
            part_number="PRT-001",
            part_name="连接板",
            revision="B",
            quantity=2,
            item_type="Part"
        )
        assert item.remark == ""

    def test_bom_item_to_dict(self):
        """测试转换为字典"""
        item = BomItem(
            level=2,
            part_number="PRT-002",
            part_name="螺栓 M8x30",
            revision="A",
            quantity=4,
            item_type="Part",
            remark="标准件"
        )
        d = item.to_dict()
        assert d["层级"] == 2
        assert d["零件编号"] == "PRT-002"
        assert d["零件名称"] == "螺栓 M8x30"
        assert d["版本号"] == "A"
        assert d["数量"] == 4
        assert d["类型"] == "Part"
        assert d["备注"] == "标准件"

    def test_bom_item_with_missing_fields(self):
        """测试缺失字段用 N/A 填充"""
        item = BomItem(
            level=2,
            part_number="PRT-003",
            part_name="",
            revision="",
            quantity=1,
            item_type="Part"
        )
        d = item.to_dict()
        assert d["零件名称"] == "N/A"
        assert d["版本号"] == "N/A"

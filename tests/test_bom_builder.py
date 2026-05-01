"""BOM 构建器测试"""
import logging
import pytest
from src.models import BomItem
from src.bom_builder import BomBuilder


class TestBomBuilder:
    def test_build_simple_bom(self):
        """测试构建简单 BOM"""
        raw_items = [
            BomItem(level=0, part_number="ASM-001", part_name="总装配", revision="A", quantity=1, item_type="Product"),
            BomItem(level=1, part_number="PRT-001", part_name="连接板", revision="B", quantity=1, item_type="Part"),
            BomItem(level=1, part_number="PRT-002", part_name="螺栓", revision="A", quantity=1, item_type="Part"),
        ]

        builder = BomBuilder()
        result = builder.build(raw_items)

        assert len(result) == 3
        assert result[0].quantity == 1
        assert result[1].quantity == 1
        assert result[2].quantity == 1

    def test_merge_duplicate_parts(self):
        """测试合并相同零件并累加数量"""
        raw_items = [
            BomItem(level=0, part_number="ASM-001", part_name="总装配", revision="A", quantity=1, item_type="Product"),
            BomItem(level=1, part_number="PRT-001", part_name="连接板", revision="B", quantity=1, item_type="Part"),
            BomItem(level=1, part_number="PRT-001", part_name="连接板", revision="B", quantity=1, item_type="Part"),
            BomItem(level=1, part_number="PRT-001", part_name="连接板", revision="B", quantity=1, item_type="Part"),
        ]

        builder = BomBuilder()
        result = builder.build(raw_items)

        assert len(result) == 2
        assert result[0].part_number == "ASM-001"
        assert result[0].quantity == 1
        assert result[1].part_number == "PRT-001"
        assert result[1].quantity == 3

    def test_merge_preserves_min_level(self):
        """测试合并时保留最小层级"""
        raw_items = [
            BomItem(level=1, part_number="PRT-001", part_name="连接板", revision="B", quantity=1, item_type="Part"),
            BomItem(level=2, part_number="PRT-001", part_name="连接板", revision="B", quantity=1, item_type="Part"),
        ]

        builder = BomBuilder()
        result = builder.build(raw_items)

        assert len(result) == 1
        assert result[0].level == 1

    def test_build_adds_sequence_numbers(self):
        """测试自动添加序号"""
        raw_items = [
            BomItem(level=0, part_number="ASM-001", part_name="总装配", revision="A", quantity=1, item_type="Product"),
            BomItem(level=1, part_number="PRT-001", part_name="连接板", revision="B", quantity=1, item_type="Part"),
        ]

        builder = BomBuilder()
        result = builder.build(raw_items)
        display = builder.to_display_list(result)

        assert display[0]["序号"] == 1
        assert display[1]["序号"] == 2

    def test_build_empty_list(self):
        """测试空列表"""
        builder = BomBuilder()
        result = builder.build([])

        assert result == []

    def test_merge_conflict_logs_warning(self, caplog):
        """测试相同 part_number 但不同 part_name 时记录 warning"""
        raw_items = [
            BomItem(level=0, part_number="ASM-001", part_name="总装配", revision="A", quantity=1, item_type="Product"),
            BomItem(level=1, part_number="PRT-001", part_name="连接板", revision="B", quantity=1, item_type="Part"),
            BomItem(level=1, part_number="PRT-001", part_name="角钢", revision="B", quantity=2, item_type="Part"),
        ]

        builder = BomBuilder()
        with caplog.at_level(logging.WARNING, logger="src.bom_builder"):
            result = builder.build(raw_items)

        assert len(result) == 2
        assert result[1].part_number == "PRT-001"
        assert result[1].quantity == 3
        assert any("Metadata conflict" in record.message and "PRT-001" in record.message for record in caplog.records)
        assert any("part_name" in record.message and "连接板" in record.message for record in caplog.records)

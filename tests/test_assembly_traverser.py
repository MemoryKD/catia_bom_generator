"""装配体遍历器测试"""
import pytest
from unittest.mock import MagicMock, PropertyMock
from src.assembly_traverser import AssemblyTraverser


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


class TestAssemblyTraverser:
    def test_traverse_single_part(self):
        """测试遍历单个零件"""
        product = make_mock_product("连接板", "PRT-001", "A", children=[])

        traverser = AssemblyTraverser()
        items = traverser.traverse(product)

        assert len(items) == 1
        assert items[0].part_number == "PRT-001"
        assert items[0].level == 0
        assert items[0].item_type == "Part"

    def test_traverse_assembly_with_children(self):
        """测试遍历包含子零件的装配体"""
        child1 = make_mock_product("连接板", "PRT-001", "A", children=[])
        child2 = make_mock_product("螺栓", "PRT-002", "B", children=[])
        root = make_mock_product("总装配", "ASM-001", "C", children=[child1, child2])

        traverser = AssemblyTraverser()
        items = traverser.traverse(root)

        assert len(items) == 3
        assert items[0].part_number == "ASM-001"
        assert items[0].level == 0
        assert items[0].item_type == "Product"
        assert items[1].part_number == "PRT-001"
        assert items[1].level == 1
        assert items[2].part_number == "PRT-002"
        assert items[2].level == 1

    def test_traverse_nested_assembly(self):
        """测试遍历多层嵌套装配体"""
        grandchild = make_mock_product("垫片", "PRT-003", "A", children=[])
        child = make_mock_product("子装配", "SUB-001", "B", children=[grandchild])
        root = make_mock_product("总装配", "ASM-001", "A", children=[child])

        traverser = AssemblyTraverser()
        items = traverser.traverse(root)

        assert len(items) == 3
        assert items[0].level == 0
        assert items[1].level == 1
        assert items[2].level == 2

    def test_traverse_handles_missing_attributes(self):
        """测试属性缺失时用默认值填充"""
        product = MagicMock()
        product.Name = ""
        product.PartNumber = "PRT-004"
        product.Revision = ""
        type(product.Products).Count = PropertyMock(return_value=0)

        traverser = AssemblyTraverser()
        items = traverser.traverse(product)

        assert len(items) == 1
        assert items[0].part_name == ""
        assert items[0].revision == ""

    def test_traverse_with_exception(self):
        """测试遍历过程中遇到异常时跳过该节点"""
        child = make_mock_product("正常零件", "PRT-001", "A", children=[])
        bad_child = MagicMock()
        type(bad_child).Name = PropertyMock(side_effect=Exception("属性读取失败"))
        type(bad_child).PartNumber = PropertyMock(side_effect=Exception("属性读取失败"))
        type(bad_child).Revision = PropertyMock(side_effect=Exception("属性读取失败"))

        root = make_mock_product("总装配", "ASM-001", "A", children=[child, bad_child])

        traverser = AssemblyTraverser()
        items = traverser.traverse(root)

        assert len(items) == 2

    def test_get_type_returns_part_on_exception(self):
        """测试 Products.Count 抛异常时 _get_type 返回 Part"""
        product = MagicMock()
        type(product).Products = PropertyMock(side_effect=Exception("COM error"))

        traverser = AssemblyTraverser()
        result = traverser._get_type(product)

        assert result == "Part"

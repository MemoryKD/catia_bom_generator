"""装配体遍历与属性提取"""
import logging
from typing import List

from src.models import BomItem

logger = logging.getLogger(__name__)

MAX_DEPTH = 50


class AssemblyTraverser:
    """递归遍历 CATIA 装配体，提取零件属性"""

    def traverse(self, product, level: int = 0, max_depth: int = MAX_DEPTH) -> List[BomItem]:
        """递归遍历产品树，返回 BomItem 列表"""
        if level > max_depth:
            logger.warning(f"超过最大递归深度 {max_depth}，停止遍历")
            return []

        items = []

        try:
            item = BomItem(
                level=level,
                part_number=getattr(product, "PartNumber", "N/A"),
                part_name=getattr(product, "Name", "N/A"),
                revision=getattr(product, "Revision", ""),
                quantity=1,
                item_type=self._get_type(product),
            )
            items.append(item)
        except Exception as e:
            logger.warning(f"提取属性失败(层级 {level}): {e}")
            return items

        try:
            children_count = product.Products.Count
            for i in range(1, children_count + 1):
                try:
                    child = product.Products.Item(i)
                    items.extend(self.traverse(child, level + 1, max_depth))
                except Exception as e:
                    logger.warning(f"遍历子节点 {i} 失败: {e}")
        except Exception as e:
            logger.warning(f"获取子节点列表失败: {e}")

        return items

    def _get_type(self, product) -> str:
        """判断节点类型：Product(装配体) 或 Part(零件)"""
        try:
            if product.Products.Count > 0:
                return "Product"
            return "Part"
        except Exception:
            return "Part"

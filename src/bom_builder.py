"""BOM 数据汇总与统计"""
import logging
from collections import OrderedDict
from typing import List

from src.models import BomItem

logger = logging.getLogger(__name__)


class BomBuilder:
    """汇总遍历结果，合并相同零件，统计数量"""

    def build(self, raw_items: List[BomItem]) -> List[BomItem]:
        """构建 BOM：合并相同 PartNumber，累加数量，保留最小层级"""
        if not raw_items:
            return []

        merged = OrderedDict()

        for item in raw_items:
            key = item.part_number
            if key in merged:
                existing = merged[key]
                self._warn_if_metadata_conflict(existing, item)
                merged[key] = BomItem(
                    level=min(existing.level, item.level),
                    part_number=existing.part_number,
                    part_name=existing.part_name,
                    revision=existing.revision,
                    quantity=existing.quantity + item.quantity,
                    item_type=existing.item_type,
                    remark=existing.remark,
                )
            else:
                merged[key] = BomItem(
                    level=item.level,
                    part_number=item.part_number,
                    part_name=item.part_name,
                    revision=item.revision,
                    quantity=item.quantity,
                    item_type=item.item_type,
                    remark=item.remark,
                )

        return list(merged.values())

    def _warn_if_metadata_conflict(self, existing: BomItem, incoming: BomItem) -> None:
        """当合并的条目元数据不一致时记录警告"""
        conflicts = []
        if existing.part_name != incoming.part_name:
            conflicts.append(f"part_name: '{existing.part_name}' vs '{incoming.part_name}'")
        if existing.revision != incoming.revision:
            conflicts.append(f"revision: '{existing.revision}' vs '{incoming.revision}'")
        if existing.item_type != incoming.item_type:
            conflicts.append(f"item_type: '{existing.item_type}' vs '{incoming.item_type}'")
        if existing.remark != incoming.remark:
            conflicts.append(f"remark: '{existing.remark}' vs '{incoming.remark}'")
        if conflicts:
            logger.warning(
                "Metadata conflict for part_number '%s': %s",
                existing.part_number,
                "; ".join(conflicts),
            )

    def to_display_list(self, bom_items: List[BomItem]) -> List[dict]:
        """转换为显示列表（含序号）"""
        display = []
        for idx, item in enumerate(bom_items, 1):
            d = item.to_dict()
            d["序号"] = idx
            display.append(d)
        return display

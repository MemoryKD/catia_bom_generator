"""BOM 数据模型"""
from dataclasses import dataclass, field


@dataclass
class BomItem:
    """BOM 条目"""
    level: int
    part_number: str
    part_name: str
    revision: str
    quantity: int
    item_type: str  # "Product" 或 "Part"
    remark: str = field(default="")

    def to_dict(self) -> dict:
        """转换为字典，用于 Excel 输出"""
        return {
            "层级": self.level,
            "零件编号": self.part_number,
            "零件名称": self.part_name if self.part_name else "N/A",
            "版本号": self.revision if self.revision else "N/A",
            "数量": self.quantity,
            "类型": self.item_type,
            "备注": self.remark if self.remark else "",
        }

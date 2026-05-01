"""CATIA COM 连接管理"""
import logging
import os
from typing import Optional

import win32com.client

logger = logging.getLogger(__name__)


class CatiaConnector:
    """CATIA COM 连接器"""

    def __init__(self):
        self._catia = None
        self._doc = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False

    def connect(self) -> bool:
        """连接 CATIA 应用，成功返回 True"""
        try:
            self._catia = win32com.client.Dispatch("CATIA.Application")
            logger.info("已连接 CATIA")
            return True
        except Exception:
            logger.exception("连接 CATIA 失败")
            return False

    def open_document(self, file_path: str):
        """打开 CATIA 文档，返回文档对象"""
        if not self._catia:
            raise RuntimeError("未连接 CATIA，请先调用 connect()")
        if not file_path or not file_path.strip():
            raise ValueError("file_path 不能为空")
        # 标准化路径：确保使用反斜杠和绝对路径
        normalized_path = os.path.normpath(file_path)
        logger.info(f"尝试打开文档: {normalized_path}")
        try:
            self._doc = self._catia.Documents.Open(normalized_path)
        except Exception as e:
            logger.error(f"打开文档失败: {normalized_path}, 错误: {e}")
            raise RuntimeError(f"无法打开文件: {normalized_path}\n{e}") from e
        logger.info(f"已打开文档: {normalized_path}")
        return self._doc

    def get_product(self):
        """获取当前文档的 Product 对象"""
        if not self._doc:
            raise RuntimeError("未打开文档，请先调用 open_document()")
        return self._doc.Product

    def close_document(self):
        """关闭当前文档（不关闭 CATIA）"""
        if self._doc:
            try:
                self._doc.Close()
                logger.info("已关闭文档")
            except Exception as e:
                logger.warning(f"关闭文档时出错: {e}")
            finally:
                self._doc = None

    def disconnect(self):
        """断开连接"""
        self.close_document()
        if self._catia is not None:
            del self._catia
        self._catia = None
        logger.info("已断开 CATIA 连接")

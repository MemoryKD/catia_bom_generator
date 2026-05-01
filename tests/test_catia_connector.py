"""CATIA 连接器测试"""
import pytest
from unittest.mock import patch, MagicMock
from src.catia_connector import CatiaConnector


class TestCatiaConnector:
    @patch("src.catia_connector.win32com.client")
    def test_connect_success(self, mock_com):
        """测试成功连接 CATIA"""
        mock_catia = MagicMock()
        mock_com.Dispatch.return_value = mock_catia

        connector = CatiaConnector()
        result = connector.connect()

        assert result is True
        mock_com.Dispatch.assert_called_once_with("CATIA.Application")

    @patch("src.catia_connector.win32com.client")
    def test_connect_failure(self, mock_com):
        """测试连接 CATIA 失败"""
        mock_com.Dispatch.side_effect = Exception("CATIA not running")

        connector = CatiaConnector()
        result = connector.connect()

        assert result is False

    @patch("src.catia_connector.win32com.client")
    def test_open_document(self, mock_com):
        """测试打开文档"""
        mock_catia = MagicMock()
        mock_doc = MagicMock()
        mock_catia.Documents.Open.return_value = mock_doc
        mock_com.Dispatch.return_value = mock_catia

        connector = CatiaConnector()
        connector.connect()
        doc = connector.open_document(r"C:\test\assembly.CATProduct")

        assert doc is not None
        mock_catia.Documents.Open.assert_called_once_with(r"C:\test\assembly.CATProduct")

    @patch("src.catia_connector.win32com.client")
    def test_close_document(self, mock_com):
        """测试关闭文档"""
        mock_catia = MagicMock()
        mock_doc = MagicMock()
        mock_catia.Documents.Open.return_value = mock_doc
        mock_com.Dispatch.return_value = mock_catia

        connector = CatiaConnector()
        connector.connect()
        connector.open_document(r"C:\test\assembly.CATProduct")
        connector.close_document()

        mock_doc.Close.assert_called_once()

    @patch("src.catia_connector.win32com.client")
    def test_get_product(self, mock_com):
        """测试获取 Product 对象"""
        mock_catia = MagicMock()
        mock_doc = MagicMock()
        mock_product = MagicMock()
        mock_doc.Product = mock_product
        mock_catia.Documents.Open.return_value = mock_doc
        mock_com.Dispatch.return_value = mock_catia

        connector = CatiaConnector()
        connector.connect()
        connector.open_document(r"C:\test\assembly.CATProduct")
        product = connector.get_product()

        assert product is mock_product

    @patch("src.catia_connector.win32com.client")
    def test_disconnect(self, mock_com):
        """测试断开连接"""
        mock_catia = MagicMock()
        mock_com.Dispatch.return_value = mock_catia

        connector = CatiaConnector()
        connector.connect()
        connector.disconnect()

        assert connector._catia is None
        assert connector._doc is None

    def test_open_document_not_connected(self):
        """测试未连接时打开文档抛出 RuntimeError"""
        connector = CatiaConnector()
        with pytest.raises(RuntimeError, match="未连接 CATIA"):
            connector.open_document(r"C:\test\assembly.CATProduct")

    def test_get_product_no_document(self):
        """测试未打开文档时获取 Product 抛出 RuntimeError"""
        connector = CatiaConnector()
        with pytest.raises(RuntimeError, match="未打开文档"):
            connector.get_product()

    @patch("src.catia_connector.win32com.client")
    def test_open_document_empty_path(self, mock_com):
        """测试空文件路径抛出 ValueError"""
        mock_catia = MagicMock()
        mock_com.Dispatch.return_value = mock_catia

        connector = CatiaConnector()
        connector.connect()

        with pytest.raises(ValueError, match="file_path 不能为空"):
            connector.open_document("")
        with pytest.raises(ValueError, match="file_path 不能为空"):
            connector.open_document(None)
        with pytest.raises(ValueError, match="file_path 不能为空"):
            connector.open_document("   ")

    @patch("src.catia_connector.win32com.client")
    def test_context_manager(self, mock_com):
        """测试 context manager 自动断开连接"""
        mock_catia = MagicMock()
        mock_com.Dispatch.return_value = mock_catia

        with CatiaConnector() as connector:
            assert connector._catia is mock_catia

        assert connector._catia is None

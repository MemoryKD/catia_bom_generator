"""tkinter GUI 界面"""
import logging
import os
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from datetime import datetime

from src.catia_connector import CatiaConnector
from src.assembly_traverser import AssemblyTraverser
from src.bom_builder import BomBuilder
from src.excel_exporter import ExcelExporter

logger = logging.getLogger(__name__)


class BomGeneratorApp:
    """CATIA BOM 生成器 GUI"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CATIA BOM 生成器")
        self.root.geometry("600x450")
        self.root.resizable(False, False)

        self._build_ui()

    def _build_ui(self):
        """构建界面"""
        frame_file = tk.Frame(self.root)
        frame_file.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(frame_file, text="CATIA 文件:").pack(side=tk.LEFT)
        self.entry_file = tk.Entry(frame_file, width=45)
        self.entry_file.pack(side=tk.LEFT, padx=5)
        tk.Button(frame_file, text="浏览", command=self._browse_file).pack(side=tk.LEFT)

        frame_output = tk.Frame(self.root)
        frame_output.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(frame_output, text="输出目录:  ").pack(side=tk.LEFT)
        self.entry_output = tk.Entry(frame_output, width=45)
        self.entry_output.pack(side=tk.LEFT, padx=5)
        tk.Button(frame_output, text="浏览", command=self._browse_output).pack(side=tk.LEFT)

        frame_status = tk.LabelFrame(self.root, text="状态")
        frame_status.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.text_status = scrolledtext.ScrolledText(frame_status, height=12, state=tk.DISABLED)
        self.text_status.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        frame_btn = tk.Frame(self.root)
        frame_btn.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(frame_btn, text="生成 BOM", command=self._start_generate, width=15).pack(side=tk.LEFT, padx=20)
        tk.Button(frame_btn, text="退出", command=self.root.quit, width=15).pack(side=tk.RIGHT, padx=20)

    def _browse_file(self):
        """选择 CATIA 文件"""
        filetypes = [
            ("CATIA 文件", "*.CATProduct *.CATPart"),
            ("所有文件", "*.*"),
        ]
        path = filedialog.askopenfilename(filetypes=filetypes)
        if path:
            self.entry_file.delete(0, tk.END)
            self.entry_file.insert(0, path)
            if not self.entry_output.get():
                self.entry_output.delete(0, tk.END)
                self.entry_output.insert(0, os.path.dirname(path))

    def _browse_output(self):
        """选择输出目录"""
        path = filedialog.askdirectory()
        if path:
            self.entry_output.delete(0, tk.END)
            self.entry_output.insert(0, path)

    def _log(self, message: str):
        """在状态区域追加消息"""
        self.text_status.config(state=tk.NORMAL)
        self.text_status.insert(tk.END, f"> {message}\n")
        self.text_status.see(tk.END)
        self.text_status.config(state=tk.DISABLED)

    def _start_generate(self):
        """在新线程中启动生成"""
        file_path = self.entry_file.get().strip()
        output_dir = self.entry_output.get().strip()

        if not file_path:
            messagebox.showwarning("提示", "请选择 CATIA 文件")
            return

        if not output_dir:
            output_dir = os.path.dirname(file_path)

        if not os.path.isdir(output_dir):
            messagebox.showwarning("提示", "输出目录不存在")
            return

        if not file_path.lower().endswith((".catproduct", ".catpart")):
            messagebox.showwarning("提示", "请选择 .CATProduct 或 .CATPart 文件")
            return

        self._set_buttons_state(tk.DISABLED)
        self.text_status.config(state=tk.NORMAL)
        self.text_status.delete("1.0", tk.END)
        self.text_status.config(state=tk.DISABLED)

        thread = threading.Thread(target=self._generate, args=(file_path, output_dir), daemon=True)
        thread.start()

    def _generate(self, file_path: str, output_dir: str):
        """生成 BOM（在子线程中运行）"""
        try:
            self.root.after(0, self._log, "正在连接 CATIA...")
            with CatiaConnector() as connector:
                if not connector.connect():
                    self.root.after(0, self._log, "错误: 连接 CATIA 失败，请确保 CATIA 已启动")
                    self.root.after(0, lambda: messagebox.showerror("错误", "连接 CATIA 失败，请确保 CATIA 已启动"))
                    return

                self.root.after(0, self._log, f"正在打开文件: {os.path.basename(file_path)}")
                connector.open_document(file_path)
                product = connector.get_product()

                self.root.after(0, self._log, "正在遍历装配体...")
                traverser = AssemblyTraverser()
                raw_items = traverser.traverse(product)
                self.root.after(0, self._log, f"读取完成，共 {len(raw_items)} 个节点")

                builder = BomBuilder()
                bom_items = builder.build(raw_items)
                self.root.after(0, self._log, f"合并后共 {len(bom_items)} 条 BOM 记录")

                source_name = os.path.splitext(os.path.basename(file_path))[0]
                date_str = datetime.now().strftime("%Y%m%d")
                output_filename = f"BOM_{source_name}_{date_str}.xlsx"
                output_path = os.path.join(output_dir, output_filename)

                exporter = ExcelExporter()
                exporter.export(bom_items, output_path, source_file=os.path.basename(file_path))
                self.root.after(0, self._log, f"BOM 已生成: {output_filename}")

            self.root.after(0, self._log, "完成！正在打开输出目录...")
            subprocess.Popen(["explorer", os.path.realpath(output_dir)])

        except Exception as e:
            self.root.after(0, self._log, f"错误: {e}")
            logger.exception("生成 BOM 时出错")
        finally:
            self.root.after(0, self._set_buttons_state, tk.NORMAL)

    def _set_buttons_state(self, state):
        """设置按钮状态"""
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Button):
                        child.config(state=state)

    def run(self):
        """启动 GUI"""
        self.root.mainloop()


def main():
    """程序入口"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    app = BomGeneratorApp()
    app.run()

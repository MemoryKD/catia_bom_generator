# CATIA BOM 自动生成器

从 CATIA 装配体文件（.CATProduct / .CATPart）自动提取零件信息，按行业标准格式生成 Excel BOM 表。

## 功能

- 自动连接 CATIA 应用，读取装配体文件
- 递归遍历装配体层级，提取零件属性（编号、名称、版本、类型）
- 相同零件自动合并，数量累加
- 输出 Excel (.xlsx)，格式参照 GB/T 26099
- 简易 GUI 界面，操作直观

## 环境要求

- Windows 操作系统
- CATIA V5/V6 已安装并可运行
- Python 3.8+

## 安装

```bash
pip install -r requirements.txt
```

依赖：
- `pywin32` — CATIA COM 接口
- `openpyxl` — Excel 读写

## 使用

1. 启动 CATIA 应用
2. 运行程序：

```bash
python main.py
```

3. 在界面中选择 .CATProduct 或 .CATPart 文件
4. 选择输出目录（默认与源文件同目录）
5. 点击「生成 BOM」
6. 完成后自动打开输出目录

## 项目结构

```
catia_bom_generator/
├── src/
│   ├── catia_connector.py    # CATIA COM 连接管理
│   ├── assembly_traverser.py # 装配体遍历与属性提取
│   ├── bom_builder.py        # BOM 数据汇总与统计
│   ├── excel_exporter.py     # Excel 输出
│   ├── models.py             # 数据模型
│   └── gui.py                # tkinter GUI 界面
├── tests/                    # 测试文件
├── main.py                   # 入口文件
├── requirements.txt          # 依赖列表
└── README.md
```

## 运行测试

```bash
pytest tests/ -v
```

## BOM 输出格式

| 序号 | 层级 | 零件编号 | 零件名称 | 版本号 | 数量 | 类型 | 备注 |
|------|------|----------|----------|--------|------|------|------|
| 1 | 0 | ASM-001 | 总装配体 | A | 1 | Product | |
| 2 | 1 | SUB-001 | 子装配体1 | B | 1 | Product | |
| 3 | 2 | PRT-001 | 连接板 | C | 2 | Part | |

层级通过缩进展示装配体树结构。

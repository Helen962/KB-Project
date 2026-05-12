import openpyxl
import pandas as pd


class ExcelParser:
    """Excel 文件解析器"""

    @staticmethod
    def parse(file_path):
        """
        解析 Excel 文件，提取文本内容

        Args:
            file_path: Excel 文件路径

        Returns:
            str: 提取的文本内容
        """
        try:
            # 使用 pandas 读取所有工作表
            excel_file = pd.ExcelFile(file_path)
            all_content = []

            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)

                # 添加工作表名称
                all_content.append(f"=== {sheet_name} ===")

                # 转换为文本
                content = df.to_string(index=False)
                all_content.append(content)

            return '\n\n'.join(all_content)

        except Exception as e:
            raise Exception(f"Excel 文件解析失败: {str(e)}")

    @staticmethod
    def parse_with_structure(file_path):
        """
        解析 Excel 文件，保留结构信息

        Args:
            file_path: Excel 文件路径

        Returns:
            dict: 包含所有工作表的结构化数据
        """
        try:
            excel_file = pd.ExcelFile(file_path)
            sheets_data = {}

            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)

                # 转换为字典列表
                sheets_data[sheet_name] = {
                    'columns': df.columns.tolist(),
                    'data': df.to_dict('records'),
                    'shape': df.shape
                }

            return sheets_data

        except Exception as e:
            raise Exception(f"Excel 文件解析失败: {str(e)}")

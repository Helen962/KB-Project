from docx import Document


class DocxParser:
    """Word 文档解析器"""

    @staticmethod
    def parse(file_path):
        """
        解析 Word 文档，提取文本内容

        Args:
            file_path: Word 文档路径

        Returns:
            str: 提取的文本内容
        """
        try:
            doc = Document(file_path)
            paragraphs = []

            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    paragraphs.append(paragraph.text)

            # 提取表格内容
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        paragraphs.append(row_text)

            return '\n\n'.join(paragraphs)

        except Exception as e:
            raise Exception(f"Word 文档解析失败: {str(e)}")

    @staticmethod
    def parse_with_structure(file_path):
        """
        解析 Word 文档，保留结构信息

        Args:
            file_path: Word 文档路径

        Returns:
            dict: 包含段落和表格的结构化数据
        """
        try:
            doc = Document(file_path)
            content = {
                'paragraphs': [],
                'tables': []
            }

            # 提取段落
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content['paragraphs'].append({
                        'text': paragraph.text,
                        'style': paragraph.style.name
                    })

            # 提取表格
            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)
                content['tables'].append(table_data)

            return content

        except Exception as e:
            raise Exception(f"Word 文档解析失败: {str(e)}")

import pdfplumber
from pathlib import Path


class PDFParser:
    """PDF 文件解析器"""

    @staticmethod
    def parse(file_path):
        """
        解析 PDF 文件，提取文本内容

        Args:
            file_path: PDF 文件路径

        Returns:
            str: 提取的文本内容
        """
        text_content = []

        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)

            return '\n\n'.join(text_content)

        except Exception as e:
            raise Exception(f"PDF 解析失败: {str(e)}")

    @staticmethod
    def parse_with_metadata(file_path):
        """
        解析 PDF 文件，提取文本内容和元数据

        Args:
            file_path: PDF 文件路径

        Returns:
            dict: 包含文本内容和元数据的字典
        """
        pages_content = []

        try:
            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    if text:
                        pages_content.append({
                            'page_number': i + 1,
                            'content': text
                        })

                metadata = {
                    'total_pages': len(pdf.pages),
                    'metadata': pdf.metadata
                }

            return {
                'pages': pages_content,
                'metadata': metadata
            }

        except Exception as e:
            raise Exception(f"PDF 解析失败: {str(e)}")

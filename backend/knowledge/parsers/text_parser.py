class TextParser:
    """纯文本解析器"""

    @staticmethod
    def parse(file_path):
        """
        读取文本文件内容

        Args:
            file_path: 文本文件路径

        Returns:
            str: 文本内容
        """
        try:
            # 尝试多种编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']

            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    return content
                except UnicodeDecodeError:
                    continue

            raise Exception("无法识别文件编码")

        except Exception as e:
            raise Exception(f"文本文件解析失败: {str(e)}")

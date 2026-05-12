from PIL import Image
import pytesseract


class ImageParser:
    """图片 OCR 解析器"""

    @staticmethod
    def parse(file_path):
        """
        使用 OCR 从图片中提取文本

        Args:
            file_path: 图片文件路径

        Returns:
            str: 提取的文本内容
        """
        try:
            # 打开图片
            image = Image.open(file_path)

            # 使用 Tesseract OCR 提取文本
            # 支持中英文混合识别
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')

            return text.strip()

        except Exception as e:
            raise Exception(f"图片 OCR 解析失败: {str(e)}")

    @staticmethod
    def parse_with_confidence(file_path):
        """
        使用 OCR 从图片中提取文本，包含置信度信息

        Args:
            file_path: 图片文件路径

        Returns:
            dict: 包含文本和置信度的字典
        """
        try:
            image = Image.open(file_path)

            # 获取详细的 OCR 结果
            data = pytesseract.image_to_data(image, lang='chi_sim+eng', output_type=pytesseract.Output.DICT)

            # 提取文本和置信度
            text_blocks = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 0:  # 过滤掉置信度为 -1 的结果
                    text_blocks.append({
                        'text': data['text'][i],
                        'confidence': data['conf'][i]
                    })

            # 合并文本
            full_text = ' '.join([block['text'] for block in text_blocks if block['text'].strip()])

            return {
                'text': full_text,
                'blocks': text_blocks
            }

        except Exception as e:
            raise Exception(f"图片 OCR 解析失败: {str(e)}")

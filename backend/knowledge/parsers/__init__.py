from .pdf_parser import PDFParser
from .docx_parser import DocxParser
from .excel_parser import ExcelParser
from .image_parser import ImageParser
from .url_parser import URLParser
from .text_parser import TextParser


def get_parser(file_type):
    """
    根据文件类型获取对应的解析器

    Args:
        file_type: 文件类型 (pdf, docx, xlsx, txt, image, url)

    Returns:
        Parser: 对应的解析器类
    """
    parsers = {
        'pdf': PDFParser,
        'docx': DocxParser,
        'xlsx': ExcelParser,
        'txt': TextParser,
        'image': ImageParser,
        'url': URLParser,
    }

    parser = parsers.get(file_type)
    if not parser:
        raise ValueError(f"不支持的文件类型: {file_type}")

    return parser


__all__ = [
    'PDFParser',
    'DocxParser',
    'ExcelParser',
    'ImageParser',
    'URLParser',
    'TextParser',
    'get_parser',
]

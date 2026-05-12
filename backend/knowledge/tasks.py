from celery import shared_task
from django.utils import timezone
from .models import File, KnowledgeChunk
from .parsers import get_parser
from .embedder import Embedder
from .vector_store import VectorStore
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os


@shared_task
def process_file_task(file_id, tags=None):
    """
    异步处理文件：解析、分块、向量化、存储

    Args:
        file_id: 文件 ID
        tags: 标签列表
    """
    try:
        file_obj = File.objects.get(id=file_id)
        file_obj.status = 'processing'
        file_obj.save()

        # 根据文件类型选择解析器
        parser = get_parser(file_obj.file_type)

        # 解析文件内容
        if file_obj.file_type == 'url':
            content = parser.parse(file_obj.file_path)
        else:
            # 构建完整文件路径
            from django.conf import settings
            full_path = os.path.join(settings.MEDIA_ROOT, file_obj.file_path)
            content = parser.parse(full_path)

        # 处理内容
        process_content(file_obj, content, tags)

        file_obj.status = 'completed'
        file_obj.processed_time = timezone.now()
        file_obj.save()

    except Exception as e:
        file_obj.status = 'failed'
        file_obj.error_message = str(e)
        file_obj.save()
        raise


@shared_task
def process_text_task(file_id, content, tags=None):
    """
    异步处理文本内容：分块、向量化、存储

    Args:
        file_id: 文件 ID
        content: 文本内容
        tags: 标签列表
    """
    try:
        file_obj = File.objects.get(id=file_id)
        file_obj.status = 'processing'
        file_obj.save()

        # 处理内容
        process_content(file_obj, content, tags)

        file_obj.status = 'completed'
        file_obj.processed_time = timezone.now()
        file_obj.save()

    except Exception as e:
        file_obj.status = 'failed'
        file_obj.error_message = str(e)
        file_obj.save()
        raise


@shared_task
def process_url_task(file_id, url, tags=None):
    """
    异步处理 URL：抓取、分块、向量化、存储

    Args:
        file_id: 文件 ID
        url: URL 地址
        tags: 标签列表
    """
    try:
        file_obj = File.objects.get(id=file_id)
        file_obj.status = 'processing'
        file_obj.save()

        # 解析 URL
        from .parsers import URLParser
        content = URLParser.parse(url)

        # 处理内容
        process_content(file_obj, content, tags)

        file_obj.status = 'completed'
        file_obj.processed_time = timezone.now()
        file_obj.save()

    except Exception as e:
        file_obj.status = 'failed'
        file_obj.error_message = str(e)
        file_obj.save()
        raise


def process_content(file_obj, content, tags=None):
    """
    处理内容：分块、向量化、存储

    Args:
        file_obj: 文件对象
        content: 文本内容
        tags: 标签列表
    """
    # 文本分块
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", "。", "！", "？", " ", ""]
    )
    chunks = splitter.split_text(content)

    # 初始化向量化和存储模块
    embedder = Embedder()
    vector_store = VectorStore()

    # 处理每个文本块
    for i, chunk in enumerate(chunks):
        # 生成向量 ID
        vector_id = f"{file_obj.id}_{i}"

        # 创建知识块记录
        knowledge_chunk = KnowledgeChunk.objects.create(
            file=file_obj,
            content=chunk,
            chunk_index=i,
            char_count=len(chunk),
            vector_id=vector_id,
            tags=tags or []
        )

        # 向量化
        embedding = embedder.embed(chunk)

        # 存储到向量数据库
        vector_store.add(
            id=vector_id,
            embedding=embedding,
            metadata={
                'file_id': file_obj.id,
                'chunk_id': knowledge_chunk.id,
                'file_name': file_obj.file_name,
                'file_type': file_obj.file_type,
                'tags': tags or []
            }
        )


@shared_task
def delete_file_vectors_task(file_id):
    """
    删除文件相关的所有向量

    Args:
        file_id: 文件 ID
    """
    try:
        # 获取文件的所有知识块
        chunks = KnowledgeChunk.objects.filter(file_id=file_id)
        vector_ids = [chunk.vector_id for chunk in chunks]

        # 从向量数据库删除
        if vector_ids:
            vector_store = VectorStore()
            vector_store.delete_batch(vector_ids)

        # 删除数据库记录
        chunks.delete()

    except Exception as e:
        raise Exception(f"删除向量失败: {str(e)}")

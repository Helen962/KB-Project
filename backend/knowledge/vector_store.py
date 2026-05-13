import chromadb
from chromadb.config import Settings
from django.conf import settings as django_settings


class VectorStore:
    """向量数据库管理类（使用 Chroma）"""

    def __init__(self):
        """初始化 Chroma 客户端"""
        persist_dir = str(django_settings.CHROMA_PERSIST_DIR)

        self.client = chromadb.PersistentClient(
            path=settings.VECTOR_DB_PATH,
            settings=Settings(
                anonymized_telemetry=False,  # 禁用遥测
                allow_reset=True
            )
        )

        # 获取或创建集合
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            metadata={"description": "个人知识库向量存储"}
        )

    def add(self, id, embedding, metadata=None):
        """
        添加单个向量

        Args:
            id: 向量 ID
            embedding: 向量数据
            metadata: 元数据
        """
        self.collection.add(
            ids=[str(id)],
            embeddings=[embedding],
            metadatas=[metadata] if metadata else None
        )

    def add_batch(self, ids, embeddings, metadatas=None):
        """
        批量添加向量

        Args:
            ids: 向量 ID 列表
            embeddings: 向量列表
            metadatas: 元数据列表
        """
        self.collection.add(
            ids=[str(id) for id in ids],
            embeddings=embeddings,
            metadatas=metadatas
        )

    def search(self, query_embedding, top_k=5, filter_dict=None):
        """
        搜索相似向量

        Args:
            query_embedding: 查询向量
            top_k: 返回结果数量
            filter_dict: 过滤条件

        Returns:
            dict: 搜索结果
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter_dict
        )

        return results

    def delete(self, id):
        """
        删除向量

        Args:
            id: 向量 ID
        """
        self.collection.delete(ids=[str(id)])

    def delete_batch(self, ids):
        """
        批量删除向量

        Args:
            ids: 向量 ID 列表
        """
        self.collection.delete(ids=[str(id) for id in ids])

    def get(self, id):
        """
        获取向量

        Args:
            id: 向量 ID

        Returns:
            dict: 向量数据
        """
        result = self.collection.get(ids=[str(id)])
        return result

    def count(self):
        """
        获取向量总数

        Returns:
            int: 向量数量
        """
        return self.collection.count()

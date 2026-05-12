from sentence_transformers import SentenceTransformer
from django.conf import settings


class Embedder:
    """文本向量化模块"""

    def __init__(self):
        """初始化 Embedding 模型"""
        model_name = settings.EMBEDDING_MODEL
        self.model = SentenceTransformer(model_name)

    def embed(self, text):
        """
        将文本转换为向量

        Args:
            text: 输入文本

        Returns:
            list: 文本向量
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def embed_batch(self, texts):
        """
        批量将文本转换为向量

        Args:
            texts: 文本列表

        Returns:
            list: 向量列表
        """
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def get_dimension(self):
        """
        获取向量维度

        Returns:
            int: 向量维度
        """
        return self.model.get_sentence_embedding_dimension()

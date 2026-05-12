from django.db import models
from django.utils import timezone


class File(models.Model):
    """文件信息表"""
    FILE_TYPES = [
        ('pdf', 'PDF'),
        ('docx', 'Word'),
        ('xlsx', 'Excel'),
        ('txt', 'Text'),
        ('image', 'Image'),
        ('url', 'URL'),
    ]

    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    ]

    file_name = models.CharField(max_length=255, verbose_name='文件名')
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, verbose_name='文件类型')
    file_path = models.CharField(max_length=500, verbose_name='文件路径')
    file_size = models.BigIntegerField(default=0, verbose_name='文件大小(字节)')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='处理状态')
    error_message = models.TextField(blank=True, null=True, verbose_name='错误信息')
    upload_time = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
    processed_time = models.DateTimeField(blank=True, null=True, verbose_name='处理完成时间')

    class Meta:
        db_table = 'files'
        ordering = ['-upload_time']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['file_type']),
        ]

    def __str__(self):
        return self.file_name


class KnowledgeChunk(models.Model):
    """知识块表（文本分块后的存储）"""
    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name='chunks', verbose_name='所属文件')
    content = models.TextField(verbose_name='文本内容')
    chunk_index = models.IntegerField(verbose_name='块序号')
    char_count = models.IntegerField(verbose_name='字符数')

    # 向量数据库中的 ID
    vector_id = models.CharField(max_length=100, unique=True, verbose_name='向量ID')

    # 元数据
    page_number = models.IntegerField(blank=True, null=True, verbose_name='页码')
    tags = models.JSONField(default=list, blank=True, verbose_name='标签')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'knowledge_chunks'
        ordering = ['file', 'chunk_index']
        indexes = [
            models.Index(fields=['file', 'chunk_index']),
            models.Index(fields=['vector_id']),
        ]

    def __str__(self):
        return f"{self.file.file_name} - Chunk {self.chunk_index}"


class ChatSession(models.Model):
    """聊天会话表"""
    session_id = models.CharField(max_length=100, unique=True, verbose_name='会话ID')
    title = models.CharField(max_length=255, blank=True, verbose_name='会话标题')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'chat_sessions'
        ordering = ['-updated_at']

    def __str__(self):
        return self.title or f"Session {self.session_id}"


class ChatMessage(models.Model):
    """聊天消息表"""
    ROLE_CHOICES = [
        ('user', '用户'),
        ('assistant', '助手'),
    ]

    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages', verbose_name='所属会话')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, verbose_name='角色')
    content = models.TextField(verbose_name='消息内容')

    # 引用的知识块（用于显示来源）
    referenced_chunks = models.ManyToManyField(KnowledgeChunk, blank=True, verbose_name='引用的知识块')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'chat_messages'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"

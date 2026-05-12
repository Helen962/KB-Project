from rest_framework import serializers
from .models import File, KnowledgeChunk, ChatSession, ChatMessage


class FileSerializer(serializers.ModelSerializer):
    """文件序列化器"""
    class Meta:
        model = File
        fields = ['id', 'file_name', 'file_type', 'file_path', 'file_size',
                  'status', 'error_message', 'upload_time', 'processed_time']
        read_only_fields = ['id', 'upload_time', 'processed_time']


class KnowledgeChunkSerializer(serializers.ModelSerializer):
    """知识块序列化器"""
    file_name = serializers.CharField(source='file.file_name', read_only=True)

    class Meta:
        model = KnowledgeChunk
        fields = ['id', 'file', 'file_name', 'content', 'chunk_index',
                  'char_count', 'vector_id', 'page_number', 'tags', 'created_at']
        read_only_fields = ['id', 'created_at']


class ChatMessageSerializer(serializers.ModelSerializer):
    """聊天消息序列化器"""
    referenced_chunks = KnowledgeChunkSerializer(many=True, read_only=True)

    class Meta:
        model = ChatMessage
        fields = ['id', 'session', 'role', 'content', 'referenced_chunks', 'created_at']
        read_only_fields = ['id', 'created_at']


class ChatSessionSerializer(serializers.ModelSerializer):
    """聊天会话序列化器"""
    messages = ChatMessageSerializer(many=True, read_only=True)
    message_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatSession
        fields = ['id', 'session_id', 'title', 'message_count', 'messages',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_message_count(self, obj):
        return obj.messages.count()

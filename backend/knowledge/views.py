from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.files.storage import default_storage
from django.utils import timezone
from .models import File, KnowledgeChunk, ChatSession, ChatMessage
from .serializers import (
    FileSerializer, KnowledgeChunkSerializer,
    ChatSessionSerializer, ChatMessageSerializer
)
from .tasks import process_file_task, process_text_task, process_url_task, delete_file_vectors_task
from .embedder import Embedder
from .vector_store import VectorStore
from .llm_client import LLMClient
import uuid
import os


class FileViewSet(viewsets.ModelViewSet):
    """文件管理 ViewSet"""
    queryset = File.objects.all()
    serializer_class = FileSerializer

    @action(detail=False, methods=['post'])
    def upload(self, request):
        """文件上传"""
        file = request.FILES.get('file')
        tags = request.data.getlist('tags', [])

        if not file:
            return Response(
                {'error': '没有上传文件'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 保存文件
        file_path = default_storage.save(f'uploads/{file.name}', file)

        # 创建文件记录
        file_obj = File.objects.create(
            file_name=file.name,
            file_type=self._get_file_type(file.name),
            file_path=file_path,
            file_size=file.size,
            status='pending'
        )

        # 异步处理文件
        process_file_task.delay(file_obj.id, tags)

        return Response(
            FileSerializer(file_obj).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['post'])
    def submit_text(self, request):
        """提交文本内容"""
        content = request.data.get('content')
        tags = request.data.get('tags', [])

        if not content:
            return Response(
                {'error': '文本内容不能为空'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 创建文本记录
        file_obj = File.objects.create(
            file_name=f'文本_{timezone.now().strftime("%Y%m%d_%H%M%S")}',
            file_type='txt',
            file_path='',
            file_size=len(content.encode('utf-8')),
            status='pending'
        )

        # 异步处理文本
        process_text_task.delay(file_obj.id, content, tags)

        return Response(
            FileSerializer(file_obj).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['post'])
    def import_url(self, request):
        """从 URL 导入内容"""
        url = request.data.get('url')
        tags = request.data.get('tags', [])
        confirm = request.data.get('confirm', False)

        if not url:
            return Response(
                {'error': 'URL 不能为空'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not confirm:
            # 预览模式：只抓取内容，不保存
            from .parsers.url_parser import URLParser
            try:
                preview_data = URLParser.parse_with_metadata(url)
                return Response(preview_data)
            except Exception as e:
                return Response(
                    {'error': f'URL 解析失败: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            # 确认导入：保存到知识库
            file_obj = File.objects.create(
                file_name=f'URL_{timezone.now().strftime("%Y%m%d_%H%M%S")}',
                file_type='url',
                file_path=url,
                file_size=0,
                status='pending'
            )

            process_url_task.delay(file_obj.id, url, tags)

            return Response(
                FileSerializer(file_obj).data,
                status=status.HTTP_201_CREATED
            )

    def destroy(self, request, *args, **kwargs):
        """删除文件及其向量"""
        instance = self.get_object()

        # 异步删除向量
        delete_file_vectors_task.delay(instance.id)

        # 删除文件
        if instance.file_path and instance.file_type != 'url':
            try:
                default_storage.delete(instance.file_path)
            except:
                pass

        # 删除数据库记录
        instance.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)

    def _get_file_type(self, filename):
        """根据文件名获取文件类型"""
        ext = filename.lower().split('.')[-1]
        type_map = {
            'pdf': 'pdf',
            'doc': 'docx',
            'docx': 'docx',
            'txt': 'txt',
            'xls': 'xlsx',
            'xlsx': 'xlsx',
            'jpg': 'image',
            'jpeg': 'image',
            'png': 'image',
        }
        return type_map.get(ext, 'txt')


class KnowledgeChunkViewSet(viewsets.ReadOnlyModelViewSet):
    """知识块查询 ViewSet"""
    queryset = KnowledgeChunk.objects.all()
    serializer_class = KnowledgeChunkSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        file_id = self.request.query_params.get('file_id')
        if file_id:
            queryset = queryset.filter(file_id=file_id)
        return queryset


class ChatViewSet(viewsets.ViewSet):
    """聊天对话 ViewSet"""

    @action(detail=False, methods=['post'])
    def ask(self, request):
        """
        问答接口

        请求参数:
            question: 用户问题
            session_id: 会话 ID（可选）
            top_k: 检索数量（可选，默认 5）
        """
        question = request.data.get('question')
        session_id = request.data.get('session_id')
        top_k = request.data.get('top_k', 5)

        if not question:
            return Response(
                {'error': '问题不能为空'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # 创建或获取会话
            if session_id:
                session = ChatSession.objects.get(session_id=session_id)
            else:
                session_id = str(uuid.uuid4())
                session = ChatSession.objects.create(
                    session_id=session_id,
                    title=question[:50]
                )

            # 保存用户消息
            user_message = ChatMessage.objects.create(
                session=session,
                role='user',
                content=question
            )

            # 向量化问题
            embedder = Embedder()
            question_embedding = embedder.embed(question)

            # 检索相关知识
            vector_store = VectorStore()
            search_results = vector_store.search(
                query_embedding=question_embedding,
                top_k=top_k
            )

            # 获取知识块详情
            chunk_ids = []
            context_chunks = []

            if search_results['ids'] and len(search_results['ids'][0]) > 0:
                for i, vector_id in enumerate(search_results['ids'][0]):
                    try:
                        chunk = KnowledgeChunk.objects.get(vector_id=vector_id)
                        chunk_ids.append(chunk.id)
                        context_chunks.append({
                            'content': chunk.content,
                            'file_name': chunk.file.file_name,
                            'chunk_id': chunk.id
                        })
                    except KnowledgeChunk.DoesNotExist:
                        continue

            # 使用 LLM 生成回答
            llm_client = LLMClient()

            if context_chunks:
                answer = llm_client.generate_with_context(
                    question=question,
                    context_chunks=context_chunks
                )
            else:
                answer = "抱歉，我在知识库中没有找到相关信息来回答您的问题。请尝试上传相关文档或换一个问题。"

            # 保存助手消息
            assistant_message = ChatMessage.objects.create(
                session=session,
                role='assistant',
                content=answer
            )

            # 关联引用的知识块
            if chunk_ids:
                assistant_message.referenced_chunks.set(chunk_ids)

            # 返回结果
            return Response({
                'session_id': session_id,
                'question': question,
                'answer': answer,
                'referenced_chunks': KnowledgeChunkSerializer(
                    assistant_message.referenced_chunks.all(),
                    many=True
                ).data
            })

        except Exception as e:
            return Response(
                {'error': f'处理失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['get'])
    def sessions(self, request):
        """获取所有会话"""
        sessions = ChatSession.objects.all()
        serializer = ChatSessionSerializer(sessions, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def session_messages(self, request):
        """获取会话消息"""
        session_id = request.query_params.get('session_id')

        if not session_id:
            return Response(
                {'error': '会话 ID 不能为空'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            session = ChatSession.objects.get(session_id=session_id)
            messages = session.messages.all()
            serializer = ChatMessageSerializer(messages, many=True)
            return Response(serializer.data)
        except ChatSession.DoesNotExist:
            return Response(
                {'error': '会话不存在'},
                status=status.HTTP_404_NOT_FOUND
            )

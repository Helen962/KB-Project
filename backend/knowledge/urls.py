from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FileViewSet, KnowledgeChunkViewSet, ChatViewSet

router = DefaultRouter()
router.register(r'files', FileViewSet, basename='file')
router.register(r'chunks', KnowledgeChunkViewSet, basename='chunk')
router.register(r'chat', ChatViewSet, basename='chat')

urlpatterns = [
    path('', include(router.urls)),
]

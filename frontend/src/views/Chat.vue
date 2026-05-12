<template>
  <div class="chat-page">
    <el-row :gutter="20">
      <!-- 会话列表 -->
      <el-col :span="6">
        <el-card class="session-card">
          <template #header>
            <div class="card-header">
              <span>会话历史</span>
              <el-button type="primary" size="small" @click="createNewSession">
                <el-icon><Plus /></el-icon>
                新会话
              </el-button>
            </div>
          </template>
          <el-scrollbar height="calc(100vh - 250px)">
            <div
              v-for="session in sessions"
              :key="session.id"
              class="session-item"
              :class="{ active: currentSessionId === session.session_id }"
              @click="selectSession(session.session_id)"
            >
              <div class="session-title">{{ session.title || '新会话' }}</div>
              <div class="session-time">{{ formatTime(session.updated_at) }}</div>
            </div>
            <el-empty v-if="sessions.length === 0" description="暂无会话" />
          </el-scrollbar>
        </el-card>
      </el-col>

      <!-- 聊天区域 -->
      <el-col :span="18">
        <el-card class="chat-card">
          <el-scrollbar ref="scrollbarRef" height="calc(100vh - 350px)">
            <div class="messages-container">
              <div
                v-for="(message, index) in messages"
                :key="index"
                class="message-item"
                :class="message.role"
              >
                <div class="message-avatar">
                  <el-icon :size="24" v-if="message.role === 'user'">
                    <User />
                  </el-icon>
                  <el-icon :size="24" v-else>
                    <ChatDotRound />
                  </el-icon>
                </div>
                <div class="message-content">
                  <div class="message-text">{{ message.content }}</div>
                  <div
                    v-if="message.referenced_chunks && message.referenced_chunks.length > 0"
                    class="message-sources"
                  >
                    <el-divider content-position="left">引用来源</el-divider>
                    <div class="source-list">
                      <el-tag
                        v-for="chunk in message.referenced_chunks"
                        :key="chunk.id"
                        class="source-tag"
                        type="info"
                      >
                        {{ chunk.file_name }} - 片段 {{ chunk.chunk_index + 1 }}
                      </el-tag>
                    </div>
                  </div>
                </div>
              </div>
              <div v-if="loading" class="message-item assistant">
                <div class="message-avatar">
                  <el-icon :size="24">
                    <ChatDotRound />
                  </el-icon>
                </div>
                <div class="message-content">
                  <div class="message-text">正在思考中...</div>
                </div>
              </div>
              <el-empty v-if="messages.length === 0 && !loading" description="开始对话吧" />
            </div>
          </el-scrollbar>

          <!-- 输入区域 -->
          <div class="input-area">
            <el-input
              v-model="question"
              type="textarea"
              :rows="3"
              placeholder="输入你的问题..."
              @keydown.enter.prevent="handleSend"
            />
            <div class="input-actions">
              <el-button type="primary" @click="handleSend" :loading="loading">
                <el-icon><Promotion /></el-icon>
                发送
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { askQuestion, getSessions, getSessionMessages } from '@/api/knowledge'

const sessions = ref<any[]>([])
const currentSessionId = ref<string>('')
const messages = ref<any[]>([])
const question = ref('')
const loading = ref(false)
const scrollbarRef = ref()

// 创建新会话
const createNewSession = () => {
  currentSessionId.value = ''
  messages.value = []
  question.value = ''
}

// 选择会话
const selectSession = async (sessionId: string) => {
  currentSessionId.value = sessionId
  await loadSessionMessages(sessionId)
}

// 加载会话列表
const loadSessions = async () => {
  try {
    const response: any = await getSessions()
    sessions.value = response
  } catch (error) {
    ElMessage.error('加载会话列表失败')
  }
}

// 加载会话消息
const loadSessionMessages = async (sessionId: string) => {
  try {
    const response: any = await getSessionMessages(sessionId)
    messages.value = response
    scrollToBottom()
  } catch (error) {
    ElMessage.error('加载消息失败')
  }
}

// 发送消息
const handleSend = async () => {
  if (!question.value.trim()) {
    ElMessage.warning('请输入问题')
    return
  }

  const userQuestion = question.value
  question.value = ''

  // 添加用户消息到界面
  messages.value.push({
    role: 'user',
    content: userQuestion
  })

  scrollToBottom()

  loading.value = true
  try {
    const response: any = await askQuestion({
      question: userQuestion,
      session_id: currentSessionId.value || undefined,
      top_k: 5
    })

    // 更新会话 ID
    if (!currentSessionId.value) {
      currentSessionId.value = response.session_id
      await loadSessions()
    }

    // 添加助手回答
    messages.value.push({
      role: 'assistant',
      content: response.answer,
      referenced_chunks: response.referenced_chunks || []
    })

    scrollToBottom()
  } catch (error) {
    ElMessage.error('发送失败')
    // 移除用户消息
    messages.value.pop()
  } finally {
    loading.value = false
  }
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (scrollbarRef.value) {
      const scrollbar = scrollbarRef.value
      scrollbar.setScrollTop(scrollbar.wrapRef.scrollHeight)
    }
  })
}

// 格式化时间
const formatTime = (time: string) => {
  const date = new Date(time)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (days === 0) {
    return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  } else if (days === 1) {
    return '昨天'
  } else if (days < 7) {
    return `${days}天前`
  } else {
    return date.toLocaleDateString('zh-CN')
  }
}

// 初始化
onMounted(() => {
  loadSessions()
})
</script>

<style scoped>
.chat-page {
  height: calc(100vh - 120px);
}

.session-card,
.chat-card {
  height: calc(100vh - 120px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.session-item {
  padding: 12px;
  cursor: pointer;
  border-radius: 4px;
  margin-bottom: 8px;
  transition: all 0.3s;
}

.session-item:hover {
  background-color: #f5f7fa;
}

.session-item.active {
  background-color: #e6f7ff;
  border-left: 3px solid #1890ff;
}

.session-title {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-time {
  font-size: 12px;
  color: #999;
}

.messages-container {
  padding: 20px;
}

.message-item {
  display: flex;
  margin-bottom: 20px;
}

.message-item.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f0f0f0;
  flex-shrink: 0;
}

.message-item.user .message-avatar {
  background-color: #1890ff;
  color: white;
  margin-left: 12px;
}

.message-item.assistant .message-avatar {
  background-color: #52c41a;
  color: white;
  margin-right: 12px;
}

.message-content {
  max-width: 70%;
}

.message-text {
  padding: 12px 16px;
  border-radius: 8px;
  background-color: #f5f7fa;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.message-item.user .message-text {
  background-color: #1890ff;
  color: white;
}

.message-sources {
  margin-top: 12px;
}

.source-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.source-tag {
  cursor: pointer;
}

.input-area {
  padding: 16px;
  border-top: 1px solid #e8e8e8;
  background-color: white;
}

.input-actions {
  margin-top: 12px;
  text-align: right;
}
</style>

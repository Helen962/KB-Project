<template>
  <div class="upload-page">
    <el-card class="upload-card">
      <template #header>
        <div class="card-header">
          <span>上传知识到知识库</span>
        </div>
      </template>

      <el-tabs v-model="activeTab" type="border-card">
        <!-- 文件上传 -->
        <el-tab-pane label="文件上传" name="file">
          <el-upload
            ref="uploadRef"
            class="upload-demo"
            drag
            action="/api/files/upload/"
            :on-success="handleUploadSuccess"
            :on-error="handleUploadError"
            :before-upload="beforeUpload"
            :file-list="fileList"
            multiple
            accept=".pdf,.docx,.doc,.txt,.xlsx,.xls,.jpg,.jpeg,.png"
          >
            <el-icon class="el-icon--upload" :size="67">
              <UploadFilled />
            </el-icon>
            <div class="el-upload__text">
              拖拽文件到此处或 <em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                支持 PDF、Word、Excel、TXT、图片等格式，单个文件不超过 50MB
              </div>
            </template>
          </el-upload>
        </el-tab-pane>

        <!-- 文本粘贴 -->
        <el-tab-pane label="文本粘贴" name="text">
          <el-input
            v-model="textContent"
            type="textarea"
            :rows="15"
            placeholder="在此粘贴或输入文本内容..."
            show-word-limit
            maxlength="50000"
          />
          <div class="text-actions">
            <el-button type="primary" @click="submitText" :loading="submitting">
              提交文本
            </el-button>
            <el-button @click="textContent = ''">清空</el-button>
          </div>
        </el-tab-pane>

        <!-- URL 导入 -->
        <el-tab-pane label="URL 导入" name="url">
          <el-input
            v-model="urlInput"
            placeholder="输入网页 URL，例如：https://example.com/article"
            clearable
          >
            <template #append>
              <el-button
                type="primary"
                @click="importFromUrl"
                :loading="importing"
              >
                导入
              </el-button>
            </template>
          </el-input>
          <div class="url-preview" v-if="urlPreview">
            <el-divider>预览内容</el-divider>
            <h3>{{ urlPreview.title }}</h3>
            <p class="preview-content">{{ urlPreview.content.substring(0, 500) }}...</p>
            <el-button type="success" @click="confirmUrlImport">
              确认导入
            </el-button>
          </div>
        </el-tab-pane>
      </el-tabs>

      <!-- 标签输入 -->
      <el-divider>添加标签（可选）</el-divider>
      <div class="tags-section">
        <el-tag
          v-for="tag in tags"
          :key="tag"
          closable
          @close="removeTag(tag)"
          class="tag-item"
        >
          {{ tag }}
        </el-tag>
        <el-input
          v-if="inputVisible"
          ref="inputRef"
          v-model="inputValue"
          class="tag-input"
          size="small"
          @keyup.enter="handleInputConfirm"
          @blur="handleInputConfirm"
        />
        <el-button v-else class="button-new-tag" size="small" @click="showInput">
          + 添加标签
        </el-button>
      </div>
    </el-card>

    <!-- 上传历史 -->
    <el-card class="history-card">
      <template #header>
        <div class="card-header">
          <span>最近上传</span>
          <el-button type="primary" size="small" @click="loadUploadHistory">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>
      <el-table :data="uploadHistory" style="width: 100%" v-loading="loading">
        <el-table-column prop="file_name" label="文件名" />
        <el-table-column prop="file_type" label="类型" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="upload_time" label="上传时间" width="180">
          <template #default="scope">
            {{ formatTime(scope.row.upload_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="scope">
            <el-button
              size="small"
              type="danger"
              @click="deleteFile(scope.row)"
              :disabled="scope.row.status === 'processing'"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { uploadFile, submitText as submitTextApi, importUrl, getFiles, deleteFile as deleteFileApi } from '@/api/knowledge'

const activeTab = ref('file')
const fileList = ref([])
const textContent = ref('')
const urlInput = ref('')
const urlPreview = ref<any>(null)
const tags = ref<string[]>([])
const inputVisible = ref(false)
const inputValue = ref('')
const inputRef = ref()
const submitting = ref(false)
const importing = ref(false)
const uploadHistory = ref<any[]>([])
const loading = ref(false)

// 文件上传前验证
const beforeUpload = (file: File) => {
  const maxSize = 50 * 1024 * 1024 // 50MB
  if (file.size > maxSize) {
    ElMessage.error('文件大小不能超过 50MB')
    return false
  }
  return true
}

// 文件上传成功
const handleUploadSuccess = (response: any) => {
  ElMessage.success('文件上传成功，正在处理中...')
  loadUploadHistory()
}

// 文件上传失败
const handleUploadError = (error: any) => {
  ElMessage.error('文件上传失败')
}

// 提交文本内容
const submitText = async () => {
  if (!textContent.value.trim()) {
    ElMessage.warning('请输入文本内容')
    return
  }

  submitting.value = true
  try {
    await submitTextApi({
      content: textContent.value,
      tags: tags.value
    })
    ElMessage.success('文本提交成功')
    textContent.value = ''
    tags.value = []
    loadUploadHistory()
  } catch (error) {
    ElMessage.error('文本提交失败')
  } finally {
    submitting.value = false
  }
}

// 从 URL 导入
const importFromUrl = async () => {
  if (!urlInput.value.trim()) {
    ElMessage.warning('请输入 URL')
    return
  }

  importing.value = true
  try {
    const response: any = await importUrl({ url: urlInput.value, confirm: false })
    urlPreview.value = response
    ElMessage.success('内容预览加载成功')
  } catch (error) {
    ElMessage.error('URL 导入失败')
  } finally {
    importing.value = false
  }
}

// 确认 URL 导入
const confirmUrlImport = async () => {
  try {
    await importUrl({
      url: urlInput.value,
      tags: tags.value,
      confirm: true
    })
    ElMessage.success('URL 导入成功')
    urlInput.value = ''
    urlPreview.value = null
    tags.value = []
    loadUploadHistory()
  } catch (error) {
    ElMessage.error('URL 导入失败')
  }
}

// 标签管理
const removeTag = (tag: string) => {
  tags.value = tags.value.filter(t => t !== tag)
}

const showInput = () => {
  inputVisible.value = true
  nextTick(() => {
    inputRef.value?.focus()
  })
}

const handleInputConfirm = () => {
  if (inputValue.value && !tags.value.includes(inputValue.value)) {
    tags.value.push(inputValue.value)
  }
  inputVisible.value = false
  inputValue.value = ''
}

// 加载上传历史
const loadUploadHistory = async () => {
  loading.value = true
  try {
    const response: any = await getFiles()
    uploadHistory.value = response.results || response
  } catch (error) {
    ElMessage.error('加载历史失败')
  } finally {
    loading.value = false
  }
}

// 删除文件
const deleteFile = async (file: any) => {
  try {
    await ElMessageBox.confirm('确定要删除这个文件吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await deleteFileApi(file.id)
    ElMessage.success('删除成功')
    loadUploadHistory()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 获取状态类型
const getStatusType = (status: string) => {
  const typeMap: Record<string, any> = {
    'completed': 'success',
    'processing': 'warning',
    'failed': 'danger',
    'pending': 'info'
  }
  return typeMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const textMap: Record<string, string> = {
    'completed': '已完成',
    'processing': '处理中',
    'failed': '失败',
    'pending': '待处理'
  }
  return textMap[status] || status
}

// 格式化时间
const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

// 初始化
onMounted(() => {
  loadUploadHistory()
})
</script>

<style scoped>
.upload-page {
  max-width: 1200px;
  margin: 0 auto;
}

.upload-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.upload-demo {
  width: 100%;
}

.text-actions {
  margin-top: 20px;
  text-align: right;
}

.url-preview {
  margin-top: 20px;
  padding: 20px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.preview-content {
  color: #666;
  line-height: 1.6;
  margin: 10px 0;
}

.tags-section {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.tag-item {
  margin: 0;
}

.tag-input {
  width: 120px;
}

.history-card {
  margin-top: 20px;
}
</style>

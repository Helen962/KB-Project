<template>
  <div class="knowledge-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>Knowledge Management</span>
          <div class="header-actions">
            <el-input
              v-model="searchText"
              placeholder="Search Knowledge..."
              style="width: 300px; margin-right: 10px"
              clearable
              @input="handleSearch"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" @click="loadFiles">
              <el-icon><Refresh /></el-icon>
              REFRESH
            </el-button>
          </div>
        </div>
      </template>

      <!-- 文件列表 -->
      <el-table :data="files" style="width: 100%" v-loading="loading">
        <el-table-column type="expand">
          <template #default="props">
            <div class="expand-content">
              <h4>Knowledge Category List</h4>
              <el-table :data="props.row.chunks" style="width: 100%">
                <el-table-column prop="chunk_index" label="序号" width="80" />
                <el-table-column prop="content" label="内容" show-overflow-tooltip />
                <el-table-column prop="char_count" label="字符数" width="100" />
                <el-table-column prop="tags" label="标签" width="200">
                  <template #default="scope">
                    <el-tag
                      v-for="tag in scope.row.tags"
                      :key="tag"
                      size="small"
                      style="margin-right: 5px"
                    >
                      {{ tag }}
                    </el-tag>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="file_name" label="文件名" min-width="200" />
        <el-table-column prop="file_type" label="类型" width="100">
          <template #default="scope">
            <el-tag :type="getFileTypeColor(scope.row.file_type)">
              {{ scope.row.file_type.toUpperCase() }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="file_size" label="大小" width="120">
          <template #default="scope">
            {{ formatFileSize(scope.row.file_size) }}
          </template>
        </el-table-column>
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
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="scope">
            <el-button
              size="small"
              @click="viewChunks(scope.row)"
              :disabled="scope.row.status !== 'completed'"
            >
              查看
            </el-button>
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

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 知识块详情对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="知识块详情"
      width="70%"
      :close-on-click-modal="false"
    >
      <el-table :data="currentChunks" style="width: 100%" max-height="500">
        <el-table-column prop="chunk_index" label="序号" width="80" />
        <el-table-column prop="content" label="内容" show-overflow-tooltip>
          <template #default="scope">
            <div class="chunk-content">{{ scope.row.content }}</div>
          </template>
        </el-table-column>
        <el-table-column prop="char_count" label="字符数" width="100" />
        <el-table-column prop="tags" label="标签" width="200">
          <template #default="scope">
            <el-tag
              v-for="tag in scope.row.tags"
              :key="tag"
              size="small"
              style="margin-right: 5px"
            >
              {{ tag }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getFiles, getChunks, deleteFile as deleteFileApi } from '@/api/knowledge'

const files = ref<any[]>([])
const loading = ref(false)
const searchText = ref('')
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const dialogVisible = ref(false)
const currentChunks = ref<any[]>([])

// 加载文件列表
const loadFiles = async () => {
  loading.value = true
  try {
    const response: any = await getFiles({
      page: currentPage.value,
      page_size: pageSize.value
    })

    files.value = response.results || response
    total.value = response.count || files.value.length

    // 为每个文件加载知识块
    for (const file of files.value) {
      if (file.status === 'completed') {
        try {
          const chunks: any = await getChunks({ file_id: file.id })
          file.chunks = chunks.results || chunks
        } catch (error) {
          file.chunks = []
        }
      } else {
        file.chunks = []
      }
    }
  } catch (error) {
    ElMessage.error('加载文件列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  // 简单的前端搜索
  // 实际项目中应该调用后端搜索接口
  loadFiles()
}

// 查看知识块
const viewChunks = async (file: any) => {
  try {
    const response: any = await getChunks({ file_id: file.id })
    currentChunks.value = response.results || response
    dialogVisible.value = true
  } catch (error) {
    ElMessage.error('加载知识块失败')
  }
}

// 删除文件
const deleteFile = async (file: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除文件 "${file.file_name}" 吗？这将同时删除相关的所有知识块。`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await deleteFileApi(file.id)
    ElMessage.success('删除成功')
    loadFiles()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 分页处理
const handleSizeChange = (val: number) => {
  pageSize.value = val
  loadFiles()
}

const handleCurrentChange = (val: number) => {
  currentPage.value = val
  loadFiles()
}

// 获取文件类型颜色
const getFileTypeColor = (type: string) => {
  const colorMap: Record<string, string> = {
    'pdf': 'danger',
    'docx': 'primary',
    'xlsx': 'success',
    'txt': 'info',
    'image': 'warning',
    'url': ''
  }
  return colorMap[type] || 'info'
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

// 格式化文件大小
const formatFileSize = (bytes: number) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}

// 格式化时间
const formatTime = (time: string) => {
  return new Date(time).toLocaleString('zh-CN')
}

// 初始化
onMounted(() => {
  loadFiles()
})
</script>

<style scoped>
.knowledge-page {
  height: calc(100vh - 120px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
}

.expand-content {
  padding: 20px;
  background-color: #f5f7fa;
}

.expand-content h4 {
  margin-bottom: 16px;
  color: #333;
}

.chunk-content {
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>

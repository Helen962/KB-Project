import api from './request'

// 文件上传
export const uploadFile = (formData: FormData) => {
  return api.post('/files/upload/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 提交文本
export const submitText = (data: { content: string; tags: string[] }) => {
  return api.post('/files/submit_text/', data)
}

// 导入 URL
export const importUrl = (data: { url: string; tags?: string[]; confirm?: boolean }) => {
  return api.post('/files/import_url/', data)
}

// 获取文件列表
export const getFiles = (params?: any) => {
  return api.get('/files/', { params })
}

// 删除文件
export const deleteFile = (id: number) => {
  return api.delete(`/files/${id}/`)
}

// 获取知识块列表
export const getChunks = (params?: any) => {
  return api.get('/chunks/', { params })
}

// 聊天问答
export const askQuestion = (data: { question: string; session_id?: string; top_k?: number }) => {
  return api.post('/chat/ask/', data)
}

// 获取会话列表
export const getSessions = () => {
  return api.get('/chat/sessions/')
}

// 获取会话消息
export const getSessionMessages = (sessionId: string) => {
  return api.get('/chat/session_messages/', { params: { session_id: sessionId } })
}

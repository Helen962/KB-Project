import { createRouter, createWebHistory } from 'vue-router'
import Upload from '@/views/Upload.vue'
import Chat from '@/views/Chat.vue'
import Knowledge from '@/views/Knowledge.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/upload'
    },
    {
      path: '/upload',
      name: 'Upload',
      component: Upload
    },
    {
      path: '/chat',
      name: 'Chat',
      component: Chat
    },
    {
      path: '/knowledge',
      name: 'Knowledge',
      component: Knowledge
    }
  ]
})

export default router

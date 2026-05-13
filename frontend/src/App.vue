<template>
  <el-container class="app-container">
    <el-aside width="220px" class="aside">
      <div class="logo">
        <el-icon :size="24"><Reading /></el-icon>
        <span class="logo-text">Helen的Matryoshka Doll</span>
      </div>
      <el-menu
        :default-active="$route.path"
        router
        class="menu"
      >
        <el-menu-item index="/upload">
          <el-icon><Upload /></el-icon>
          <span>Get More Fun Knowledge</span>
        </el-menu-item>
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span>Chat</span>
        </el-menu-item>
        <el-menu-item index="/knowledge">
          <el-icon><Files /></el-icon>
          <span>Knowledge Management</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        <span class="header-title">{{ currentTitle }}</span>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const currentTitle = computed(() => {
  const titleMap: Record<string, string> = {
    '/upload': 'Get More Fun Knowledge',
    '/chat': 'Chat',
    '/knowledge': 'Knowledge Management'
  }
  return titleMap[route.path] || 'Helen External Brain'
})
</script>

<style scoped>
.app-container {
  height: 100vh;
}

.aside {
  background-color: #001529;
  color: white;
}

.logo {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  color: white;
  font-size: 18px;
  font-weight: bold;
  background-color: #002140;
}

.logo-text {
  margin-left: 10px;
}

.menu {
  background-color: #001529;
  border-right: none;
}

.menu :deep(.el-menu-item) {
  color: rgba(255, 255, 255, 0.65);
}

.menu :deep(.el-menu-item:hover) {
  background-color: #1890ff;
  color: white;
}

.menu :deep(.el-menu-item.is-active) {
  background-color: #1890ff;
  color: white;
}

.header {
  background-color: white;
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  align-items: center;
  padding: 0 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.header-title {
  font-size: 18px;
  font-weight: 500;
  color: #333;
}

.main {
  background-color: #f0f2f5;
  padding: 24px;
}
</style>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue',
    Arial, 'Noto Sans', sans-serif;
}

#app {
  height: 100vh;
}
</style>

<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">迭代管理 Hub</div>
      <el-menu :default-active="route.path" router>
        <el-menu-item index="/dashboard">
          <span>看板</span>
        </el-menu-item>
        <el-menu-item v-if="auth.role === 'agent_lead'" index="/feedback">
          <span>负面反馈研判</span>
        </el-menu-item>
        <el-menu-item v-if="auth.role === 'agent_lead'" index="/pgsql-preview">
          <span>PGSQL 数据预览</span>
        </el-menu-item>
        <el-menu-item index="/workbench">
          <span>Badcase 工作台</span>
        </el-menu-item>
        <el-menu-item index="/work-orders">
          <span>我的待办</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span>{{ auth.displayName }} ({{ roleLabel }})</span>
        <el-button link type="primary" @click="onLogout">退出</el-button>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const roleLabel = computed(() => ({
  agent_lead: 'Agent负责人',
  ckp: 'CKP',
  business: '业务',
  kb_admin: '知识库管理',
}[auth.role ?? 'agent_lead']))

function onLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100vh; }
.aside { background: #001529; color: #fff; }
.logo { padding: 20px; font-weight: 600; font-size: 16px; color: #fff; }
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #eee;
}
</style>

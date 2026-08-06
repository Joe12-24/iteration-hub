<template>
  <div class="login-page">
    <el-card class="login-card">
      <h2>MindSearch 迭代管理</h2>
      <el-form :model="form" @submit.prevent="onSubmit">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="gaoju / jinjing / shiyu / owner_biso / admin" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>
        <el-button type="primary" native-type="submit" :loading="loading" style="width:100%">
          登录
        </el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '@/api/http'
import { useAuthStore, type UserRole } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const form = reactive({ username: 'admin', password: 'changeme' })

async function onSubmit() {
  loading.value = true
  try {
    const { data } = await http.post('/auth/login', form)
    auth.setAuth(
      data.access_token,
      data.role as UserRole,
      data.display_name,
      data.username ?? form.username,
      data.assignees ?? [],
    )
    router.push('/dashboard')
  } catch {
    ElMessage.error('登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f2f5;
}
.login-card { width: 400px; }
h2 { text-align: center; margin-bottom: 24px; }
</style>

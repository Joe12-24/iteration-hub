import { defineStore } from 'pinia'
import { ref } from 'vue'

export type UserRole = 'agent_lead' | 'ckp' | 'business' | 'kb_admin'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const role = ref<UserRole | null>(localStorage.getItem('role') as UserRole | null)
  const displayName = ref<string | null>(localStorage.getItem('displayName'))

  function setAuth(t: string, r: UserRole, name: string) {
    token.value = t
    role.value = r
    displayName.value = name
    localStorage.setItem('token', t)
    localStorage.setItem('role', r)
    localStorage.setItem('displayName', name)
  }

  function logout() {
    token.value = null
    role.value = null
    displayName.value = null
    localStorage.clear()
  }

  return { token, role, displayName, setAuth, logout }
})

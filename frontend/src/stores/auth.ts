import { defineStore } from 'pinia'
import { ref } from 'vue'

export type UserRole = 'agent_lead' | 'ckp' | 'business' | 'kb_admin'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  const role = ref<UserRole | null>(localStorage.getItem('role') as UserRole | null)
  const displayName = ref<string | null>(localStorage.getItem('displayName'))
  const username = ref<string | null>(localStorage.getItem('username'))
  const assignees = ref<string[]>(JSON.parse(localStorage.getItem('assignees') || '[]'))

  function setAuth(
    t: string,
    r: UserRole,
    name: string,
    user = 'admin',
    userAssignees: string[] = [],
  ) {
    token.value = t
    role.value = r
    displayName.value = name
    username.value = user
    assignees.value = userAssignees
    localStorage.setItem('token', t)
    localStorage.setItem('role', r)
    localStorage.setItem('displayName', name)
    localStorage.setItem('username', user)
    localStorage.setItem('assignees', JSON.stringify(userAssignees))
  }

  function logout() {
    token.value = null
    role.value = null
    displayName.value = null
    username.value = null
    assignees.value = []
    localStorage.clear()
  }

  return { token, role, displayName, username, assignees, setAuth, logout }
})

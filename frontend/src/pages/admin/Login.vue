<template>
  <div class="center-stage">
    <div class="kiosk-card page login-card">
      <div class="head">
        <span class="icon-tile"><Icon name="lock" :size="26" /></span>
        <h2>Admin sign in</h2>
        <p class="muted">Enter your kiosk operator credentials</p>
      </div>

      <form @submit.prevent="handleLogin" class="form">
        <div class="field">
          <label>Username</label>
          <input type="text" v-model="username" placeholder="admin" required />
        </div>

        <div class="field">
          <label>Password</label>
          <input type="password" v-model="password" placeholder="••••••••" required />
        </div>

        <p v-if="errorMsg" class="error"><Icon name="alert" :size="18" /> {{ errorMsg }}</p>

        <button
          type="submit"
          class="kiosk-btn kiosk-btn-primary btn-block"
          :class="{ 'is-loading': isLoggingIn }"
          :disabled="isLoggingIn">
          {{ isLoggingIn ? '' : 'Sign in' }}
        </button>
      </form>

      <p class="demo">Default: <strong>admin</strong> / <strong>admin123</strong></p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useRouter } from 'vue-router'
import api from '../../services/api'

const username = ref('admin')
const password = ref('admin123')
const errorMsg = ref('')
const isLoggingIn = ref(false)

const auth = useAuthStore()
const router = useRouter()

const handleLogin = async () => {
  errorMsg.value = ''
  isLoggingIn.value = true
  try {
    const res = await api.post('/auth/login', {
      username: username.value,
      password: password.value
    })
    auth.setAuth(res.data.access_token, res.data.username, res.data.role)
    router.push('/admin/dashboard')
  } catch (err: any) {
    errorMsg.value = err.response?.data?.detail || 'Invalid username or password'
  } finally {
    isLoggingIn.value = false
  }
}
</script>

<style scoped>
.login-card { width: 100%; max-width: 420px; padding: 2.5rem; }
.head { text-align: center; }
.head h2 { margin: 1rem 0 0.25rem; font-size: 1.5rem; }
.form { display: flex; flex-direction: column; gap: 1.1rem; }
.error {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.7rem 0.9rem;
  background: var(--danger-soft);
  border-radius: var(--radius-sm);
  color: var(--danger);
  font-size: 0.9rem;
}
.demo { padding-top: 1.25rem; border-top: 1px solid var(--border); text-align: center; font-size: 0.85rem; color: var(--text-muted); }
</style>

<template>
  <div class="login-container">
    <div class="kiosk-card login-card">
      <h2>🔐 Admin Portal Login</h2>
      <p class="subtitle">Enter your kiosk operator credentials</p>

      <form @submit.prevent="handleLogin" class="login-form">
        <div class="form-group">
          <label>Username</label>
          <input type="text" v-model="username" placeholder="admin" required />
        </div>

        <div class="form-group">
          <label>Password</label>
          <input type="password" v-model="password" placeholder="••••••••" required />
        </div>

        <p v-if="errorMsg" class="error-text">{{ errorMsg }}</p>

        <button type="submit" class="kiosk-btn kiosk-btn-primary submit-btn">
          Login to Dashboard →
        </button>
      </form>

      <div class="demo-credentials">
        <p>Default credentials: <strong>admin</strong> / <strong>admin123</strong></p>
      </div>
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

const auth = useAuthStore()
const router = useRouter()

const handleLogin = async () => {
  errorMsg.value = ''
  try {
    const res = await api.post('/auth/login', {
      username: username.value,
      password: password.value
    })
    auth.setAuth(res.data.access_token, res.data.username, res.data.role)
    router.push('/admin/dashboard')
  } catch (err: any) {
    errorMsg.value = err.response?.data?.detail || 'Invalid username or password'
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
}
.login-card {
  width: 100%;
  max-width: 450px;
  padding: 3rem 2.5rem;
}
.login-card h2 {
  font-size: 1.8rem;
  margin-bottom: 0.5rem;
}
.subtitle {
  color: var(--text-muted);
  margin-bottom: 2rem;
}
.login-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}
.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.form-group label {
  font-weight: 600;
  color: var(--text-muted);
}
.error-text {
  color: var(--danger);
  font-size: 0.95rem;
}
.submit-btn {
  width: 100%;
  margin-top: 1rem;
}
.demo-credentials {
  margin-top: 2rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--border);
  text-align: center;
  font-size: 0.9rem;
  color: var(--text-muted);
}
</style>

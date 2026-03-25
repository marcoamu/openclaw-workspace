<template>
  <div class="login-page">
    <div class="login-box">
      <h1>🔐 Login</h1>
      <form @submit.prevent="login">
        <input v-model="username" placeholder="Usuario" required />
        <input v-model="password" type="password" placeholder="Contraseña" required />
        <button type="submit" :disabled="loading">
          {{ loading ? '⏳' : 'Entrar' }}
        </button>
      </form>
      <p v-if="error" class="error">{{ error }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

const login = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: username.value, password: password.value })
    })
    
    const data = await res.json()
    
    if (res.ok) {
      localStorage.setItem('token', data.token)
      localStorage.setItem('user', JSON.stringify(data.user))
      router.push('/')
    } else {
      error.value = data.detail || 'Error de autenticación'
    }
  } catch (e) {
    error.value = 'Error de conexión'
  }
  
  loading.value = false
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #0a0a14;
}
.login-box {
  background: #1a1a2e;
  padding: 40px;
  border-radius: 16px;
  width: 300px;
}
.login-box h1 {
  text-align: center;
  font-size: 24px;
  margin-bottom: 30px;
  background: linear-gradient(90deg, #4ecdc4, #45b7d1);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.login-box input {
  width: 100%;
  padding: 12px;
  margin-bottom: 15px;
  background: #2d2d44;
  border: 2px solid #333;
  border-radius: 8px;
  color: #fff;
  font-size: 14px;
}
.login-box input:focus {
  outline: none;
  border-color: #4ecdc4;
}
.login-box button {
  width: 100%;
  padding: 12px;
  background: linear-gradient(135deg, #4ecdc4, #45b7d1);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
}
.login-box button:disabled {
  opacity: 0.7;
}
.error {
  color: #e74c3c;
  text-align: center;
  margin-top: 15px;
  font-size: 14px;
}
</style>

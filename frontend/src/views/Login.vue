<template>
  <div class="login-container">
    <div class="login-card">
      <h1>Personalized Learning System</h1>
      <h2>个性化学习考试系统</h2>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="登录" name="login">
          <el-form @submit.prevent="handleLogin">
            <el-form-item>
              <el-input v-model="loginForm.username" placeholder="用户名" prefix-icon="User" />
            </el-form-item>
            <el-form-item>
              <el-input v-model="loginForm.password" type="password" placeholder="密码" prefix-icon="Lock" show-password />
            </el-form-item>
            <el-button type="primary" @click="handleLogin" :loading="loading" style="width:100%">登录</el-button>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="注册" name="register">
          <el-form @submit.prevent="handleRegister">
            <el-form-item>
              <el-input v-model="registerForm.username" placeholder="用户名" prefix-icon="User" />
            </el-form-item>
            <el-form-item>
              <el-input v-model="registerForm.name" placeholder="姓名" />
            </el-form-item>
            <el-form-item>
              <el-input v-model="registerForm.password" type="password" placeholder="密码" prefix-icon="Lock" show-password />
            </el-form-item>
            <el-form-item>
              <el-select v-model="registerForm.role" style="width:100%">
                <el-option label="学生" value="student" />
                <el-option label="教师" value="teacher" />
              </el-select>
            </el-form-item>
            <el-button type="primary" @click="handleRegister" :loading="loading" style="width:100%">注册</el-button>
          </el-form>
        </el-tab-pane>
      </el-tabs>

      <div class="demo-accounts">
        <p>演示账号:</p>
        <p>管理员: admin / admin123</p>
        <p>教师: teacher / teacher123</p>
        <p>学生: student / student123</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../utils/api'

const router = useRouter()
const loading = ref(false)
const activeTab = ref('login')

const loginForm = ref({ username: '', password: '' })
const registerForm = ref({ username: '', name: '', password: '', role: 'student' })

const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.warning('Please fill in all fields')
    return
  }
  loading.value = true
  try {
    const res = await api.post('/auth/login', loginForm.value)
    localStorage.setItem('token', res.token)
    localStorage.setItem('user', JSON.stringify(res.user))
    redirectByRole(res.user.role)
  } catch (e) {
    ElMessage.error(e.detail || 'Login failed')
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  loading.value = true
  try {
    const res = await api.post('/auth/register', registerForm.value)
    localStorage.setItem('token', res.token)
    localStorage.setItem('user', JSON.stringify(res.user))
    redirectByRole(res.user.role)
  } catch (e) {
    ElMessage.error(e.detail || 'Registration failed')
  } finally {
    loading.value = false
  }
}

const redirectByRole = (role) => {
  if (role === 'admin') router.push('/admin/ai-config')
  else if (role === 'teacher') router.push('/teacher')
  else router.push('/student')
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.login-card {
  background: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.3);
  width: 400px;
}
.login-card h1 {
  text-align: center;
  margin: 0 0 5px;
  color: #333;
  font-size: 22px;
}
.login-card h2 {
  text-align: center;
  margin: 0 0 30px;
  color: #666;
  font-size: 16px;
  font-weight: normal;
}
.demo-accounts {
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px solid #eee;
  font-size: 12px;
  color: #999;
}
.demo-accounts p {
  margin: 4px 0;
}
</style>

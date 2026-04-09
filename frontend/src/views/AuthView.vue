<template>
  <div class="auth-container">
    <n-card class="auth-card" :bordered="false" size="large">
      <template #header>
        <div class="auth-header">
          <n-icon size="32" color="#1890ff">
            <DocumentTextOutline />
          </n-icon>
          <h1 class="auth-title">每日论文</h1>
          <p class="auth-subtitle">自动化论文研究助手系统</p>
        </div>
      </template>

      <n-tabs
        v-model:value="activeTab"
        size="large"
        justify-content="space-evenly"
      >
        <n-tab-pane name="login" tab="登录">
          <n-form
            ref="loginFormRef"
            :model="loginForm"
            :rules="loginRules"
            size="large"
            @submit.prevent="handleLogin"
          >
            <n-form-item path="username" label="用户名或邮箱">
              <n-input
                v-model:value="loginForm.username"
                placeholder="请输入用户名或邮箱"
                :disabled="authStore.loading"
              />
            </n-form-item>

            <n-form-item path="password" label="密码">
              <n-input
                v-model:value="loginForm.password"
                type="password"
                placeholder="请输入密码"
                :disabled="authStore.loading"
                show-password-on="click"
                @keydown.enter="handleLogin"
              />
            </n-form-item>

            <n-form-item>
              <n-button
                type="primary"
                size="large"
                :loading="authStore.loading"
                :disabled="!loginForm.username || !loginForm.password"
                block
                @click="handleLogin"
              >
                登录
              </n-button>
            </n-form-item>
          </n-form>
        </n-tab-pane>

        <n-tab-pane name="register" tab="注册">
          <n-form
            ref="registerFormRef"
            :model="registerForm"
            :rules="registerRules"
            size="large"
            @submit.prevent="handleRegister"
          >
            <n-form-item path="email" label="邮箱">
              <n-input
                v-model:value="registerForm.email"
                placeholder="请输入邮箱地址"
                :disabled="authStore.loading"
              />
            </n-form-item>

            <n-form-item path="username" label="用户名">
              <n-input
                v-model:value="registerForm.username"
                placeholder="请输入用户名"
                :disabled="authStore.loading"
              />
            </n-form-item>

            <n-form-item path="full_name" label="姓名（可选）">
              <n-input
                v-model:value="registerForm.full_name"
                placeholder="请输入真实姓名"
                :disabled="authStore.loading"
              />
            </n-form-item>

            <n-form-item path="password" label="密码">
              <n-input
                v-model:value="registerForm.password"
                type="password"
                placeholder="请输入密码（至少6位）"
                :disabled="authStore.loading"
                show-password-on="click"
              />
            </n-form-item>

            <n-form-item path="confirmPassword" label="确认密码">
              <n-input
                v-model:value="registerForm.confirmPassword"
                type="password"
                placeholder="请再次输入密码"
                :disabled="authStore.loading"
                show-password-on="click"
                @keydown.enter="handleRegister"
              />
            </n-form-item>

            <n-form-item>
              <n-button
                type="primary"
                size="large"
                :loading="authStore.loading"
                :disabled="!isRegisterFormValid"
                block
                @click="handleRegister"
              >
                注册
              </n-button>
            </n-form-item>
          </n-form>
        </n-tab-pane>
      </n-tabs>
    </n-card>

    <!-- Features section -->
    <div class="features-section">
      <h3>功能特点</h3>
      <div class="features-grid">
        <div class="feature-item">
          <n-icon size="24" color="#52c41a">
            <SearchOutline />
          </n-icon>
          <h4>智能搜索</h4>
          <p>基于研究主题自动生成关键词搜索最新论文</p>
        </div>
        <div class="feature-item">
          <n-icon size="24" color="#1890ff">
            <DocumentTextOutline />
          </n-icon>
          <h4>AI总结</h4>
          <p>使用Claude CLI生成中文论文摘要和关键要点</p>
        </div>
        <div class="feature-item">
          <n-icon size="24" color="#722ed1">
            <BookmarksOutline />
          </n-icon>
          <h4>个人收藏</h4>
          <p>收藏感兴趣的论文，支持标签和笔记</p>
        </div>
        <div class="feature-item">
          <n-icon size="24" color="#fa8c16">
            <StatsChartOutline />
          </n-icon>
          <h4>周报生成</h4>
          <p>自动生成个人研究周报，追踪学术动向</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useMessage } from 'naive-ui'
import { useAuthStore } from '@/stores/auth'
import {
  DocumentTextOutline,
  SearchOutline,
  BookmarksOutline,
  StatsChartOutline
} from '@vicons/ionicons5'

const router = useRouter()
const message = useMessage()
const authStore = useAuthStore()

const activeTab = ref('login')
const loginFormRef = ref()
const registerFormRef = ref()

// Login form
const loginForm = ref({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名或邮箱' }
  ],
  password: [
    { required: true, message: '请输入密码' }
  ]
}

// Register form
const registerForm = ref({
  email: '',
  username: '',
  full_name: '',
  password: '',
  confirmPassword: ''
})

const registerRules = {
  email: [
    { required: true, message: '请输入邮箱' },
    { type: 'email', message: '请输入有效的邮箱地址' }
  ],
  username: [
    { required: true, message: '请输入用户名' },
    { min: 3, max: 20, message: '用户名长度应在3-20个字符之间' }
  ],
  password: [
    { required: true, message: '请输入密码' },
    { min: 6, message: '密码长度至少6位' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码' },
    {
      validator: (rule: any, value: string) => {
        return value === registerForm.value.password
      },
      message: '两次输入的密码不一致'
    }
  ]
}

const isRegisterFormValid = computed(() => {
  const form = registerForm.value
  return form.email && form.username && form.password &&
         form.confirmPassword && form.password === form.confirmPassword
})

const handleLogin = async () => {
  try {
    await loginFormRef.value?.validate()
    const success = await authStore.login(loginForm.value.username, loginForm.value.password)

    if (success) {
      message.success('登录成功')
      router.push('/dashboard')
    } else {
      message.error('登录失败，请检查用户名和密码')
    }
  } catch (error) {
    message.error('请填写完整的登录信息')
  }
}

const handleRegister = async () => {
  try {
    await registerFormRef.value?.validate()
    const success = await authStore.register({
      email: registerForm.value.email,
      username: registerForm.value.username,
      password: registerForm.value.password,
      full_name: registerForm.value.full_name || undefined
    })

    if (success) {
      message.success('注册成功，即将跳转...')
      router.push('/dashboard')
    } else {
      message.error('注册失败，用户名或邮箱可能已存在')
    }
  } catch (error) {
    message.error('请检查注册信息')
  }
}
</script>

<style scoped>
.auth-container {
  min-height: 100vh;
  padding: 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 48px;
}

.auth-card {
  width: 100%;
  max-width: 400px;
  backdrop-filter: blur(10px);
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(31, 38, 135, 0.37);
}

.auth-header {
  text-align: center;
  margin-bottom: 24px;
}

.auth-title {
  margin: 12px 0 8px 0;
  font-size: 28px;
  font-weight: 600;
  color: #1890ff;
}

.auth-subtitle {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.features-section {
  max-width: 800px;
  width: 100%;
  text-align: center;
  color: white;
}

.features-section h3 {
  margin-bottom: 32px;
  font-size: 24px;
  font-weight: 600;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 24px;
}

.feature-item {
  padding: 24px 16px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  backdrop-filter: blur(10px);
}

.feature-item h4 {
  margin: 12px 0 8px 0;
  font-size: 16px;
  font-weight: 600;
}

.feature-item p {
  margin: 0;
  font-size: 14px;
  opacity: 0.9;
  line-height: 1.5;
}

@media (max-width: 768px) {
  .auth-container {
    padding: 16px;
    gap: 32px;
  }

  .features-grid {
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 16px;
  }

  .feature-item {
    padding: 16px 12px;
  }
}
</style>
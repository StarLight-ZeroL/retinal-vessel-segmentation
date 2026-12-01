<template>
  <div class="login-page">
    <!-- 动态背景 -->
    <div class="animated-bg">
      <div class="grid-overlay"></div>
      <div class="gradient-orb orb-1"></div>
      <div class="gradient-orb orb-2"></div>
      <div class="gradient-orb orb-3"></div>
      <div class="particles">
        <span v-for="n in 15" :key="n" class="particle"></span>
      </div>
    </div>

    <!-- 登录容器（带 Padding 确保不顶边） -->
    <div class="login-container">
      <!-- 左侧品牌展示 -->
      <div class="left-panel">
        <div class="brand-section">
          <div class="logo-wrapper">
            <div class="logo-glow"></div>
            <el-icon :size="64" class="logo-icon"><FirstAidKit /></el-icon>
          </div>
          <h1 class="brand-title">Retinal Vessel<br/>Segmentation</h1>
          <p class="brand-desc">AI-powered medical image analysis system</p>
        </div>
        
        <div class="features">
          <div class="feature-item">
            <div class="feature-icon">
              <el-icon><MagicStick /></el-icon>
            </div>
            <div class="feature-text">
              <h4>Deep Learning</h4>
              <p>基于 U-Net 神经网络</p>
            </div>
          </div>
          <div class="feature-item">
            <div class="feature-icon">
              <el-icon><View /></el-icon>
            </div>
            <div class="feature-text">
              <h4>High Accuracy</h4>
              <p>精准的血管分割算法</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧登录表单 -->
      <div class="right-panel">
        <div class="login-card">
          <div class="card-border-glow"></div>
          
          <div class="login-header">
            <h2>{{ $t('common.login') }}</h2>
            <p class="welcome-text">Secure Access Portal</p>
          </div>

          <el-form
            ref="loginFormRef"
            :model="loginForm"
            :rules="loginRules"
            class="login-form"
            @keyup.enter="handleLogin"
          >
            <el-form-item prop="username">
              <div class="input-wrapper">
                <el-icon class="input-icon"><User /></el-icon>
                <el-input
                  v-model="loginForm.username"
                  :placeholder="$t('login.usernamePlaceholder')"
                  size="large"
                  class="custom-input"
                />
              </div>
            </el-form-item>

            <el-form-item prop="password">
              <div class="input-wrapper">
                <el-icon class="input-icon"><Lock /></el-icon>
                <el-input
                  v-model="loginForm.password"
                  type="password"
                  :placeholder="$t('login.passwordPlaceholder')"
                  size="large"
                  show-password
                  class="custom-input"
                />
              </div>
            </el-form-item>

            <div class="form-options">
              <el-checkbox v-model="rememberMe">{{ $t('login.rememberMe') }}</el-checkbox>
              <el-button type="primary" link class="forgot-link">{{ $t('login.forgotPassword') }}</el-button>
            </div>

            <el-button
              type="primary"
              size="large"
              class="login-btn"
              :loading="loading"
              @click="handleLogin"
            >
              <span class="btn-text">{{ $t('common.login') }}</span>
              <el-icon class="btn-icon"><ArrowRight /></el-icon>
            </el-button>
          </el-form>

          <div class="divider">
            <span>{{ $t('login.or') }}</span>
          </div>

          <div class="social-login">
            <p class="register-text">
              {{ $t('login.noAccount') }}
              <el-button type="primary" link class="register-link" @click="goRegister">
                {{ $t('login.registerNow') }}
              </el-button>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, FirstAidKit, MagicStick, View, ArrowRight } from '@element-plus/icons-vue'
import { login } from '../api'
import { useUserStore } from '../stores/user'
import { useI18n } from 'vue-i18n'

const router = useRouter()
const userStore = useUserStore()
const { t } = useI18n()
const loginFormRef = ref()
const loading = ref(false)
const rememberMe = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [{ required: true, message: t('login.usernamePlaceholder'), trigger: 'blur' }],
  password: [{ required: true, message: t('login.passwordPlaceholder'), trigger: 'blur' }]
}

onMounted(() => {
  const savedUsername = localStorage.getItem('rememberedUsername')
  if (savedUsername) {
    loginForm.username = savedUsername
    rememberMe.value = true
  }
})

const handleLogin = async () => {
  const valid = await loginFormRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    const res = await login(loginForm)
    userStore.setToken(res.token)
    userStore.setUserInfo(res.user)
    
    if (rememberMe.value) {
      localStorage.setItem('rememberedUsername', loginForm.username)
    } else {
      localStorage.removeItem('rememberedUsername')
    }
    
    ElMessage.success(t('login.loginSuccess'))
    router.push('/')
  } catch (error) {
    const status = error.response?.status
    const message = error.response?.data?.message
    if (status === 401) {
      ElMessage.error(t('login.invalidCredentials'))
    } else {
      ElMessage.error(message || t('login.loginFailed'))
    }
  } finally {
    loading.value = false
  }
}

const goRegister = () => {
  router.push('/register')
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;
  overflow: hidden;
  background: #ffffff; /* 改为白色 */
  padding: 20px;
}

/* 移除深色动态背景 */
.animated-bg {
  display: none;
}

.grid-overlay {
  position: absolute;
  inset: 0;
  background-image: linear-gradient(45deg, transparent 48%, rgba(0, 242, 254, 0.05) 50%, transparent 52%);
  background-size: 30px 30px;
  pointer-events: none;
}

.gradient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.3;
  animation: float 25s infinite ease-in-out;
}

.orb-1 { width: 500px; height: 500px; background: #667eea; top: -100px; right: -50px; }
.orb-2 { width: 400px; height: 400px; background: #764ba2; bottom: -100px; left: -50px; animation-delay: -5s; }
.orb-3 { width: 300px; height: 300px; background: #00f2fe; top: 40%; left: 20%; animation-delay: -10s; }

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(40px, -40px) scale(1.1); }
}

/* 登录容器 */
.login-container {
  display: flex;
  width: 100%;
  max-width: 1100px;
  z-index: 1;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 24px;
  overflow: hidden;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
}

/* 左侧面板 */
.left-panel {
  flex: 1.2;
  padding: 60px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  border-right: 1px solid #e2e8f0;
  background: #f8fafc;
}

.brand-title {
  font-size: 48px;
  font-weight: 800;
  color: #1e293b;
  line-height: 1.1;
  margin: 20px 0;
}

.brand-desc {
  color: #64748b;
  font-size: 18px;
  font-weight: 300;
}

.logo-wrapper {
  position: relative;
  display: inline-block;
}

.logo-glow {
  display: none; /* 移除发光 */
}

.logo-icon {
  color: #0ea5e9;
}

.features {
  margin-top: 40px;
  display: flex; flex-direction: column; gap: 20px;
}

.feature-item {
  display: flex; align-items: center; gap: 15px; padding: 15px;
  background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0;
  transition: 0.3s;
}

.feature-item:hover {
  border-color: #0ea5e9; transform: translateX(10px);
}

.feature-icon {
  width: 40px; height: 40px; background: #f0f9ff; border-radius: 8px;
  display: flex; align-items: center; justify-content: center; color: #0ea5e9;
}

.feature-text h4 { color: #1e293b; margin-bottom: 4px; }
.feature-text p { color: #64748b; font-size: 14px; }

/* 右侧表单 */
.right-panel {
  flex: 1; padding: 60px; background: #ffffff; display: flex; align-items: center;
}

.login-card { width: 100%; position: relative; }
.login-header h2 { font-size: 28px; color: #1e293b; margin-bottom: 10px; }
.welcome-text { color: #64748b; font-size: 14px; }

/* 输入框自定义 */
.input-wrapper { position: relative; width: 100%; }
.input-icon { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); z-index: 2; color: #0ea5e9; }

:deep(.custom-input .el-input__wrapper) {
  background: #ffffff !important; box-shadow: none !important; border: 1px solid #cbd5e1 !important;
  border-radius: 10px !important; padding-left: 40px !important;
}

:deep(.custom-input .el-input__wrapper.is-focus) { border-color: #0ea5e9 !important; }
:deep(.custom-input .el-input__inner) { color: #1e293b !important; }
:deep(.custom-input .el-input__inner::placeholder) { color: #94a3b8 !important; }

/* 按钮 */
.login-btn {
  width: 100%; height: 50px; background: #0ea5e9; border: none; border-radius: 10px;
  color: #ffffff; font-weight: 600; margin-top: 10px; transition: 0.3s;
}
.login-btn:hover { background: #0284c7; transform: translateY(-2px); }

.form-options { display: flex; justify-content: space-between; margin-bottom: 20px; }
:deep(.el-checkbox__label) { color: #475569; }
.forgot-link { color: #64748b !important; }
.forgot-link:hover { color: #0ea5e9 !important; }

.divider { display: flex; align-items: center; margin: 30px 0; color: #94a3b8; font-size: 12px; }
.divider::before, .divider::after { content: ''; flex: 1; height: 1px; background: #e2e8f0; margin: 0 10px; }

.register-text { color: #475569; font-size: 14px; }
.register-link { color: #0ea5e9 !important; font-weight: 600; }

.register-link:hover {
  color: #4facfe !important;
  text-decoration: underline;
}

/* 响应式 */
@media (max-width: 900px) {
  .login-container { flex-direction: column; margin: 10px; }
  .left-panel { display: none; }
  .right-panel { padding: 40px 30px; }
}
</style>

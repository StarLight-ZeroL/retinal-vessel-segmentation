<template>
  <div class="register-page">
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

    <!-- 注册容器（带 Padding 确保不顶边） -->
    <div class="register-container">
      <!-- 左侧品牌/步骤展示 -->
      <div class="left-panel">
        <div class="brand-section">
          <div class="logo-wrapper">
            <div class="logo-glow"></div>
            <el-icon :size="64" class="logo-icon"><FirstAidKit /></el-icon>
          </div>
          <h1 class="brand-title">Join Us</h1>
          <p class="brand-desc">AI-powered medical image analysis system</p>
        </div>
        
        <div class="steps">
          <div class="step-item active">
            <div class="step-number">1</div>
            <div class="step-text">
              <h4>Create Account</h4>
              <p>填写注册信息</p>
            </div>
          </div>
          <div class="step-line"></div>
          <div class="step-item">
            <div class="step-number">2</div>
            <div class="step-text">
              <h4>Verification</h4>
              <p>验证您的身份</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧注册表单 -->
      <div class="right-panel">
        <div class="register-card">
          <div class="register-header">
            <h2>{{ $t('common.register') }}</h2>
            <p class="welcome-text">Create your account to get started.</p>
          </div>

          <el-form
            ref="registerFormRef"
            :model="registerForm"
            :rules="registerRules"
            class="register-form"
            @keyup.enter="handleRegister"
          >
            <el-form-item prop="username">
              <div class="input-wrapper">
                <el-icon class="input-icon"><User /></el-icon>
                <el-input
                  v-model="registerForm.username"
                  :placeholder="$t('common.username')"
                  size="large"
                  class="custom-input"
                />
              </div>
            </el-form-item>

            <el-form-item prop="password">
              <div class="input-wrapper">
                <el-icon class="input-icon"><Lock /></el-icon>
                <el-input
                  v-model="registerForm.password"
                  type="password"
                  :placeholder="$t('common.password')"
                  size="large"
                  show-password
                  class="custom-input"
                />
              </div>
            </el-form-item>

            <el-form-item prop="confirmPassword">
              <div class="input-wrapper">
                <el-icon class="input-icon"><Key /></el-icon>
                <el-input
                  v-model="registerForm.confirmPassword"
                  type="password"
                  :placeholder="$t('common.confirmPassword')"
                  size="large"
                  show-password
                  class="custom-input"
                />
              </div>
            </el-form-item>

            <div class="password-strength" v-if="registerForm.password">
              <div class="strength-bar">
                <div class="strength-fill" :style="{ width: passwordStrength + '%', background: strengthColor }"></div>
              </div>
              <span class="strength-text" :style="{ color: strengthColor }">{{ strengthText }}</span>
            </div>

            <el-button
              type="primary"
              size="large"
              class="register-btn"
              :loading="loading"
              @click="handleRegister"
            >
              <span class="btn-text">{{ $t('common.register') }}</span>
              <el-icon class="btn-icon"><ArrowRight /></el-icon>
            </el-button>
          </el-form>

          <div class="divider">
            <span>{{ $t('login.or') }}</span>
          </div>

          <div class="social-login">
            <p class="login-text">
              {{ $t('login.hasAccount') }}
              <el-button type="primary" link class="login-link" @click="goLogin">
                {{ $t('login.loginNow') }}
              </el-button>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, Key, FirstAidKit, ArrowRight } from '@element-plus/icons-vue'
import { register } from '../api'
import { useI18n } from 'vue-i18n'

const router = useRouter()
const { t } = useI18n()
const registerFormRef = ref()
const loading = ref(false)

const registerForm = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

const passwordStrength = computed(() => {
  const pwd = registerForm.password
  if (!pwd) return 0
  let strength = 0
  if (pwd.length >= 6) strength += 20
  if (pwd.length >= 10) strength += 20
  if (/[a-z]/.test(pwd)) strength += 15
  if (/[A-Z]/.test(pwd)) strength += 15
  if (/[0-9]/.test(pwd)) strength += 15
  if (/[^a-zA-Z0-9]/.test(pwd)) strength += 15
  return Math.min(strength, 100)
})

const strengthColor = computed(() => {
  const strength = passwordStrength.value
  if (strength < 40) return '#ff4d4f'
  if (strength < 70) return '#faad14'
  return '#00f2fe'
})

const strengthText = computed(() => {
  const strength = passwordStrength.value
  if (strength < 40) return t('register.weak')
  if (strength < 70) return t('register.medium')
  return t('register.strong')
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== registerForm.password) {
    callback(new Error(t('register.passwordMismatch')))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: t('login.usernamePlaceholder'), trigger: 'blur' },
    { min: 3, max: 20, message: t('register.usernameLength'), trigger: 'blur' }
  ],
  password: [
    { required: true, message: t('login.passwordPlaceholder'), trigger: 'blur' },
    { min: 6, message: t('register.passwordLength'), trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: t('register.confirmPassword'), trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const handleRegister = async () => {
  const valid = await registerFormRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await register({
      username: registerForm.username,
      password: registerForm.password
    })
    ElMessage.success(t('login.registerSuccess'))
    router.push('/login')
  } catch (error) {
    const status = error.response?.status
    const message = error.response?.data?.message
    if (status === 409) {
      ElMessage.error(t('register.usernameExists'))
    } else {
      ElMessage.error(message || t('register.registerFailed'))
    }
  } finally {
    loading.value = false
  }
}

const goLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;
  overflow: hidden;
  background: #ffffff; /* 改为白色 */
  padding: 20px;
}

/* 移除动态背景 */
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

.register-container {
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
  display: none;
}

.logo-icon {
  color: #0ea5e9;
}

.steps {
  margin-top: 40px;
  display: flex;
  flex-direction: column;
  gap: 0;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 10px 15px;
  background: #ffffff;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  margin-bottom: 5px;
  opacity: 0.6;
}

.step-item.active {
  opacity: 1;
  background: #f0f9ff;
  border-color: #0ea5e9;
}

.step-number {
  width: 32px; height: 32px;
  background: #e2e8f0;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  color: #64748b; font-weight: 600;
}

.step-item.active .step-number {
  background: #0ea5e9;
  color: #ffffff;
}

.step-text h4 { color: #1e293b; margin-bottom: 2px; font-size: 14px; }
.step-text p { color: #64748b; font-size: 12px; }

.step-line {
  width: 2px; height: 15px;
  background: #e2e8f0;
  margin-left: 30px;
}

.right-panel {
  flex: 1;
  padding: 60px;
  background: #ffffff;
  display: flex;
  align-items: center;
}

.register-card {
  width: 100%;
  position: relative;
}

.register-header h2 {
  font-size: 28px;
  color: #1e293b;
  margin-bottom: 10px;
}

.welcome-text {
  color: #64748b;
  font-size: 14px;
}

.input-wrapper {
  position: relative;
  width: 100%;
}

.input-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  z-index: 2;
  color: #0ea5e9;
}

:deep(.custom-input .el-input__wrapper) {
  background: #ffffff !important;
  box-shadow: none !important;
  border: 1px solid #cbd5e1 !important;
  border-radius: 10px !important;
  padding-left: 40px !important;
}

:deep(.custom-input .el-input__wrapper.is-focus) {
  border-color: #0ea5e9 !important;
}

:deep(.custom-input .el-input__inner) {
  color: #1e293b !important;
}

:deep(.custom-input .el-input__inner::placeholder) {
  color: #94a3b8 !important;
}

.password-strength { margin-bottom: 20px; }
.strength-bar { height: 4px; background: #e2e8f0; border-radius: 2px; margin-bottom: 5px; }
.strength-fill { height: 100%; border-radius: 2px; transition: 0.3s; }
.strength-text { font-size: 12px; }

.register-btn {
  width: 100%;
  height: 50px;
  background: #0ea5e9;
  border: none;
  border-radius: 10px;
  color: #ffffff;
  font-weight: 600;
  margin-top: 10px;
  transition: 0.3s;
}

.register-btn:hover {
  background: #0284c7;
  transform: translateY(-2px);
}

.divider {
  display: flex; align-items: center; margin: 30px 0;
  color: #94a3b8; font-size: 12px;
}
.divider::before, .divider::after { content: ''; flex: 1; height: 1px; background: #e2e8f0; margin: 0 10px; }

.login-text {
  color: #475569;
  font-size: 14px;
}

.login-link {
  color: #0ea5e9 !important;
  font-weight: 600;
}

.login-link:hover {
  color: #4facfe !important;
  text-decoration: underline;
}

@media (max-width: 900px) {
  .register-container { flex-direction: column; margin: 10px; }
  .left-panel { display: none; }
  .right-panel { padding: 40px 30px; }
}
</style>

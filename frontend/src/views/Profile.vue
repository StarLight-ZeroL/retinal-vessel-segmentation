<template>
  <div class="profile-page cyber-theme">
    <div class="hologram-header">
      <div class="hologram-line"></div>
      <div class="header-inner">
        <div class="icon-pulse-wrapper">
          <el-icon class="header-icon"><UserFilled /></el-icon>
        </div>
        <div class="title-group">
          <h2 class="cyber-title">医师 <span>个人</span> 终端</h2>
          <p class="cyber-subtitle">Physician Personal Terminal</p>
        </div>
      </div>
      <div class="hologram-line right"></div>
    </div>

    <div class="profile-grid">
      <!-- 个人信息卡片 -->
      <div class="cyber-card profile-info-card">
        <div class="card-bg-glow"></div>
        <div class="card-border-light"></div>
        <div class="card-content">
          <div class="card-title">
            <el-icon><Avatar /></el-icon>
            <h3>身份档案 IDENTITY ARCHIVE</h3>
          </div>
          
          <div class="profile-details" v-if="profile">
            <div class="detail-row">
              <span class="label">认证代号 // USERNAME</span>
              <span class="value">{{ profile.username }}</span>
            </div>
            <div class="detail-row">
              <span class="label">访问权限 // ROLE</span>
              <span class="value cyan glow-text">{{ profile.role === 'admin' ? '系统管理员' : '主治医师' }}</span>
            </div>
            <div class="detail-row">
              <span class="label">入网时间 // JOINED</span>
              <span class="value">{{ formatDate(profile.created_at) }}</span>
            </div>
            <div class="detail-row">
              <span class="label">系统状态 // STATUS</span>
              <span class="value green"><el-icon><CircleCheck /></el-icon> ONLINE</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 修改信息卡片 -->
      <div class="cyber-card edit-profile-card">
        <div class="card-bg-glow"></div>
        <div class="card-border-light"></div>
        <div class="card-content">
          <div class="card-title">
            <el-icon><Key /></el-icon>
            <h3>安全验证 SECURITY OVERRIDE</h3>
          </div>

          <div class="cyber-form">
            <div class="form-group">
              <label>旧安全密钥 // CURRENT PASSWORD</label>
              <div class="cyber-input-wrapper">
                <el-icon class="input-icon"><Lock /></el-icon>
                <input type="password" v-model="form.old_password" class="cyber-input" placeholder="输入当前密码" />
              </div>
            </div>
            
            <div class="form-group">
              <label>新安全密钥 // NEW PASSWORD</label>
              <div class="cyber-input-wrapper">
                <el-icon class="input-icon"><Key /></el-icon>
                <input type="password" v-model="form.new_password" class="cyber-input" placeholder="输入新密码 (至少6位)" />
              </div>
            </div>

            <button 
              class="cyber-btn-launch" 
              :class="{ 'is-loading': loading, 'disabled': !form.old_password || !form.new_password }"
              @click="handleSubmit"
              :disabled="!form.old_password || !form.new_password"
            >
              <div class="btn-bg"></div>
              <div class="btn-text">
                <span v-if="!loading">更新密钥 UPDATE KEY</span>
                <span v-else class="processing-text">正在验证 VERIFYING...</span>
              </div>
              <el-icon class="launch-icon" v-if="!loading"><Unlock /></el-icon>
              <el-icon class="launch-icon is-spinning" v-else><Loading /></el-icon>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getProfile, updateProfile } from '../api'
import { useI18n } from 'vue-i18n'
import { UserFilled, Avatar, Key, Lock, CircleCheck, Unlock, Loading } from '@element-plus/icons-vue'

const { t } = useI18n()
const profile = ref(null)
const loading = ref(false)

const form = reactive({
  old_password: '',
  new_password: ''
})

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

const fetchProfile = async () => {
  try {
    const res = await getProfile()
    profile.value = res
  } catch (error) {
    console.error(error)
  }
}

const handleSubmit = async () => {
  if (form.old_password && !form.new_password) {
    ElMessage({ message: '请输入新密钥', type: 'warning', customClass: 'cyber-toast' })
    return
  }
  
  loading.value = true
  try {
    if (!form.old_password || !form.new_password) {
      ElMessage({ message: '请完整输入验证信息', type: 'warning', customClass: 'cyber-toast' })
      return
    }
    
    await updateProfile({
      old_password: form.old_password,
      new_password: form.new_password
    })
    ElMessage({ message: '安全密钥更新成功', type: 'success', customClass: 'cyber-toast' })
    
    // 清空密码字段
    form.old_password = ''
    form.new_password = ''
    
    // 刷新信息
    fetchProfile()
  } catch (error) {
    console.error(error)
    ElMessage({ message: error.response?.data?.message || '密钥更新失败', type: 'error', customClass: 'cyber-toast' })
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchProfile()
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Rajdhani:wght@400;500;600;700&display=swap');

.profile-page.cyber-theme {
  font-family: 'Rajdhani', sans-serif;
  color: #334155;
  background: transparent;
  max-width: 1000px;
  margin: 0 auto;
  padding: 40px 40px 60px;
}

h1, h2, h3, h4, .cyber-title, .label {
  font-family: 'Orbitron', sans-serif;
  letter-spacing: 1px;
}

/* 顶部全息标题 */
.hologram-header {
  display: flex;
  align-items: center;
  margin-bottom: 40px;
  position: relative;
  z-index: 10;
}
.hologram-line {
  flex: 1; height: 2px;
  background: linear-gradient(90deg, transparent, rgba(0, 242, 254, 0.5), #00f2fe);
}
.hologram-line.right {
  background: linear-gradient(270deg, transparent, rgba(0, 242, 254, 0.5), #00f2fe);
}
.header-inner {
  display: flex; align-items: center; gap: 20px; padding: 0 30px;
}
.icon-pulse-wrapper {
  position: relative;
  width: 60px; height: 60px;
  background: rgba(0, 242, 254, 0.05);
  border: 1px solid #00f2fe;
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 0 10px rgba(0, 242, 254, 0.2);
}
.header-icon { font-size: 32px; color: #00f2fe; }
.cyber-title { font-size: 32px; color: #1e293b; margin: 0; text-transform: uppercase; }
.cyber-title span { color: #0ea5e9; text-shadow: none; }
.cyber-subtitle { color: #64748b; font-size: 14px; letter-spacing: 2px; margin: 4px 0 0; text-transform: uppercase; }

.profile-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 40px;
}

/* 卡片样式 */
.cyber-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 20px;
  padding: 30px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  transition: all 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.cyber-card:hover {
  transform: translateY(-5px);
  border-color: #0ea5e9;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.card-bg-glow {
  position: absolute; top: 0; left: 0; width: 100%; height: 100%;
  background: linear-gradient(135deg, rgba(14, 165, 233, 0.05), transparent);
  opacity: 0; transition: 0.4s;
}
.cyber-card:hover .card-bg-glow { opacity: 1; }

.card-border-light {
  position: absolute; top: 0; left: 0; width: 5px; height: 100%;
  background: transparent; transition: 0.4s;
}
.cyber-card:hover .card-border-light { background: #0ea5e9; }

.card-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 30px;
  color: #0ea5e9;
  font-size: 20px;
  border-bottom: 1px dashed #e2e8f0;
  padding-bottom: 15px;
}
.card-title h3 { margin: 0; color: #1e293b; font-size: 18px; }

/* 身份档案详情 */
.profile-details {
  display: flex;
  flex-direction: column;
  gap: 20px;
  position: relative;
  z-index: 1;
}
.detail-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
  background: #f8fafc;
  padding: 16px 20px;
  border-radius: 12px;
  border-left: 2px solid #e2e8f0;
  transition: 0.3s;
}
.detail-row:hover {
  background: #f0f9ff;
  border-left-color: #0ea5e9;
}
.label {
  font-size: 11px;
  color: #64748b;
  text-transform: uppercase;
}
.value {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
}
.value.cyan { color: #0ea5e9; }
.value.green { color: #10b981; display: flex; align-items: center; gap: 8px; font-family: 'Orbitron'; font-size: 16px; }

/* 表单样式 */
.cyber-form {
  display: flex;
  flex-direction: column;
  gap: 24px;
  position: relative;
  z-index: 1;
}
.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.form-group label {
  font-size: 12px;
  color: #64748b;
  font-family: 'Orbitron';
}
.cyber-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}
.input-icon {
  position: absolute;
  left: 16px;
  color: #0ea5e9;
  font-size: 18px;
  z-index: 2;
}
.cyber-input {
  width: 100%;
  height: 52px;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 12px;
  padding: 0 16px 0 46px;
  color: #1e293b;
  font-family: 'Rajdhani';
  font-size: 16px;
  font-weight: 500;
  outline: none;
  transition: 0.3s;
}
.cyber-input::placeholder { color: #94a3b8; }
.cyber-input:focus {
  border-color: #0ea5e9;
  background: #f0f9ff;
}

.cyber-btn-launch {
  margin-top: 10px;
  height: 56px;
  background: #0ea5e9; border: none; border-radius: 12px;
  position: relative; overflow: hidden; cursor: pointer;
  display: flex; align-items: center; justify-content: center; gap: 12px;
  transition: 0.3s;
}
.cyber-btn-launch.disabled {
  opacity: 0.5; cursor: not-allowed; background: #94a3b8;
}
.cyber-btn-launch .btn-bg {
  position: absolute; top: 0; left: -100%; width: 100%; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: 0.5s;
}
.cyber-btn-launch:not(.disabled):hover .btn-bg { left: 100%; }
.cyber-btn-launch:not(.disabled):hover { background: #0284c7; }
.cyber-btn-launch .btn-text { font-family: 'Orbitron'; font-size: 16px; color: #ffffff; font-weight: 600; }
.cyber-btn-launch.disabled .btn-text { color: #ffffff; }
.cyber-btn-launch .launch-icon { color: #ffffff; font-size: 20px; }
.cyber-btn-launch.disabled .launch-icon { color: #ffffff; }
.is-spinning { animation: spin 1s linear infinite; }

@keyframes spin { 100% { transform: rotate(360deg); } }

/* 响应式 */
@media (max-width: 768px) {
  .profile-grid { grid-template-columns: 1fr; }
}
</style>
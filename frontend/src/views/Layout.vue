<template>
  <div class="layout-container cyber-layout" :class="{ 'dark-mode': isDarkMode }">
    <!-- 侧边栏 -->
    <el-aside width="260px" class="sidebar cyber-panel">
      <div class="sidebar-header">
        <div class="logo-wrapper">
          <div class="logo-pulse"></div>
          <el-icon :size="32" class="logo-icon"><FirstAidKit /></el-icon>
        </div>
        <div class="brand-text">
          <span class="brand-title">Retinal<span class="cyan">AI</span></span>
          <span class="brand-subtitle">Vessel Scanner</span>
        </div>
      </div>
      
      <div class="sidebar-menu-wrapper">
        <div class="menu-label">系统导航 SYSTEM NAV</div>
        <el-menu
          :default-active="$route.path"
          router
          class="sidebar-menu"
          background-color="transparent"
          text-color="#94a3b8"
          active-text-color="#00f2fe"
        >
          <el-menu-item index="/predict" class="cyber-menu-item">
            <div class="menu-icon-wrapper"><el-icon><Aim /></el-icon></div>
            <span>血管分割分析</span>
            <div class="hover-scanline"></div>
          </el-menu-item>
          
          <el-menu-item index="/history" class="cyber-menu-item">
            <div class="menu-icon-wrapper"><el-icon><DataLine /></el-icon></div>
            <span>历史分析报告</span>
            <div class="hover-scanline"></div>
          </el-menu-item>

          <el-menu-item index="/admin" class="cyber-menu-item" v-if="userStore.userInfo?.role === 'admin'">
            <div class="menu-icon-wrapper"><el-icon><Cpu /></el-icon></div>
            <span>系统权限管理</span>
            <div class="hover-scanline"></div>
          </el-menu-item>
          
          <el-menu-item index="/profile" class="cyber-menu-item">
            <div class="menu-icon-wrapper"><el-icon><User /></el-icon></div>
            <span>医师个人终端</span>
            <div class="hover-scanline"></div>
          </el-menu-item>
        </el-menu>
      </div>
      
      <div class="sidebar-footer">
        <div class="footer-info">
          <p class="version">V 1.0.0_BETA</p>
          <p class="copyright">AI Medical System</p>
        </div>
      </div>
    </el-aside>
    
    <!-- 主内容区 -->
    <div class="main-container">
      <!-- 顶部导航 -->
      <header class="top-header cyber-header">
        <div class="header-left">
          <div class="page-title">
            <h2>{{ $route.meta.title || $t('login.title') }}</h2>
            <div class="title-underline"></div>
          </div>
        </div>
        
        <div class="header-actions">
          <div class="divider"></div>
          
          <el-dropdown trigger="click">
            <div class="user-dropdown cyber-btn">
              <div class="avatar"><el-icon><UserFilled /></el-icon></div>
              <div class="user-info">
                <span class="username">{{ userStore.username }}</span>
                <span class="role cyan">{{ userStore.userInfo?.role === 'admin' ? '系统管理员' : '主治医师' }}</span>
              </div>
              <el-icon class="arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu class="cyber-dropdown">
                <el-dropdown-item @click="router.push('/profile')">
                  <el-icon><User /></el-icon> 个人终端
                </el-dropdown-item>
                <el-dropdown-item divided @click="logout">
                  <el-icon><SwitchButton /></el-icon> 断开连接
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>
      
      <!-- 页面内容 -->
      <main class="main-content cyber-bg">
        <router-view v-slot="{ Component }">
          <transition name="cyber-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '../stores/user'
import { useI18n } from 'vue-i18n'
import { 
  FirstAidKit, Aim, DataLine, Cpu, User, 
  UserFilled, ArrowDown, SwitchButton
} from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const { t } = useI18n()
const isDarkMode = ref(true)

const logout = async () => {
  try {
    await ElMessageBox.confirm('确认退出当前账号连接？', '系统提示', {
      confirmButtonText: '确认断开',
      cancelButtonText: '取消',
      type: 'warning',
      customClass: 'cyber-msgbox'
    })
    userStore.logout()
    ElMessage({ message: '已断开系统连接', type: 'success', customClass: 'cyber-toast' })
    router.push('/login')
  } catch {
    // 取消退出
  }
}

onMounted(() => {
  document.documentElement.classList.add('dark')
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700&family=Rajdhani:wght@400;500;600;700&display=swap');

.layout-container.cyber-layout {
  display: flex;
  min-height: 100vh;
  background: #ffffff;
  font-family: 'Rajdhani', sans-serif;
  color: #1e293b;
}

/* 侧边栏 */
.sidebar.cyber-panel {
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  border-right: 1px solid #e2e8f0;
  position: relative;
  z-index: 20;
  box-shadow: 2px 0 10px rgba(0,0,0,0.02);
}

.sidebar-header {
  height: 80px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 24px;
  border-bottom: 1px solid #e2e8f0;
  background: #f8fafc;
}

.logo-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-pulse {
  display: none;
}

@keyframes pulse {
  0% { transform: scale(0.9); box-shadow: 0 0 0 0 rgba(0, 242, 254, 0.4); }
  70% { transform: scale(1.3); box-shadow: 0 0 0 10px rgba(0, 242, 254, 0); }
  100% { transform: scale(0.9); box-shadow: 0 0 0 0 rgba(0, 242, 254, 0); }
}

.logo-icon {
  color: #00f2fe;
  position: relative;
  z-index: 1;
}

.brand-text {
  display: flex;
  flex-direction: column;
  font-family: 'Orbitron', sans-serif;
}

.brand-title {
  color: #1e293b;
  font-size: 18px;
  font-weight: 700;
  line-height: 1.2;
}
.brand-title .cyan { color: #0ea5e9; text-shadow: none; }

.brand-subtitle {
  color: #64748b;
  font-size: 11px;
  letter-spacing: 1px;
}

.sidebar-menu-wrapper {
  flex: 1;
  padding: 24px 16px;
}

.menu-label {
  color: #64748b;
  font-size: 10px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 2px;
  padding: 0 12px;
  margin-bottom: 16px;
  opacity: 0.6;
}

.sidebar-menu {
  border-right: none;
}

:deep(.sidebar-menu .el-menu-item.cyber-menu-item) {
  height: 50px;
  line-height: 50px;
  border-radius: 8px;
  margin-bottom: 8px;
  padding: 0 16px !important;
  display: flex;
  align-items: center;
  gap: 12px;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
  border: 1px solid transparent;
  color: #64748b !important;
}

:deep(.sidebar-menu .el-menu-item.cyber-menu-item:hover) {
  background: #f1f5f9 !important;
}

:deep(.sidebar-menu .el-menu-item.cyber-menu-item.is-active) {
  background: #f0f9ff !important;
  border-color: #0ea5e9;
  color: #0ea5e9 !important;
}

.menu-icon-wrapper {
  font-size: 18px;
  display: flex;
  color: #64748b;
  transition: 0.3s;
}

:deep(.el-menu-item.is-active .menu-icon-wrapper) {
  color: #0ea5e9;
  text-shadow: none;
}

:deep(.sidebar-menu span) {
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 1px;
}

.hover-scanline {
  position: absolute; left: 0; top: 0; width: 2px; height: 100%;
  background: #00f2fe; box-shadow: 0 0 10px #00f2fe;
  opacity: 0; transition: 0.3s;
}
:deep(.el-menu-item.is-active .hover-scanline) { opacity: 1; }

.sidebar-footer {
  padding: 20px;
  border-top: 1px solid #e2e8f0;
  background: #f8fafc;
  text-align: center;
  font-family: 'Orbitron';
}

.version {
  color: #0ea5e9;
  font-size: 12px;
  margin-bottom: 4px;
}

.copyright {
  color: #94a3b8;
  font-size: 10px;
  letter-spacing: 1px;
}

/* 主内容区 */
.main-container {
  flex: 1;
  display: flex;
  flex-direction: column;
}

/* 顶部导航 */
.top-header.cyber-header {
  height: 80px;
  background: #ffffff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 40px;
  border-bottom: 1px solid #e2e8f0;
  box-shadow: 0 2px 10px rgba(0,0,0,0.02);
  z-index: 10;
}

.page-title h2 {
  font-size: 22px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 8px;
  font-family: 'Orbitron';
  letter-spacing: 2px;
}

.title-underline {
  height: 3px; width: 40px;
  background: #0ea5e9;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 20px;
}

/* 分隔线 */
.divider {
  width: 1px;
  height: 24px;
  background: #e2e8f0;
}

/* 用户下拉 */
.user-dropdown.cyber-btn {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 6px 16px 6px 6px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.user-dropdown.cyber-btn:hover {
  background: #f1f5f9;
  border-color: #0ea5e9;
}

.avatar {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f9ff;
  border: 1px solid #0ea5e9;
  border-radius: 50%;
  color: #0ea5e9;
}

.user-info {
  display: flex;
  flex-direction: column;
}

.username {
  color: #1e293b;
  font-size: 14px;
  font-weight: 600;
  font-family: 'Orbitron';
}

.role.cyan {
  color: #0ea5e9;
  font-size: 11px;
  text-shadow: none;
}

.arrow {
  color: #0ea5e9;
  font-size: 12px;
}

/* 页面内容 */
.main-content.cyber-bg {
  flex: 1;
  padding: 0;
  overflow-y: auto;
  position: relative;
}

/* 页面切换动画 */
.cyber-fade-enter-active,
.cyber-fade-leave-active {
  transition: opacity 0.4s ease, transform 0.4s ease;
}

.cyber-fade-enter-from {
  opacity: 0;
  transform: translateY(20px) scale(0.98);
}

.cyber-fade-leave-to {
  opacity: 0;
  transform: translateY(-20px) scale(0.98);
}
</style>
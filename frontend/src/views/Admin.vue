<template>
  <div class="admin-page cyber-theme">
    <div class="hologram-header">
      <div class="hologram-line"></div>
      <div class="header-inner">
        <div class="icon-pulse-wrapper">
          <el-icon class="header-icon"><Cpu /></el-icon>
        </div>
        <div class="title-group">
          <h2 class="cyber-title">系统 <span>权限</span> 管理</h2>
          <p class="cyber-subtitle">System Administration Terminal</p>
        </div>
      </div>
      <div class="hologram-line right"></div>
    </div>

    <div class="admin-dashboard cyber-card">
      <div class="card-bg-glow"></div>
      <div class="card-border-light"></div>
      <div class="dashboard-header card-content">
        <div class="stats-mini">
          <div class="stat-item">
            <el-icon><User /></el-icon>
            <span>总在册人员: <strong class="cyan glow-text">{{ users.length }}</strong></span>
          </div>
        </div>
        <button class="cyber-btn-launch small" @click="openAddDialog">
          <div class="btn-bg"></div>
          <div class="btn-text">
            <span>新增授权人员 ADD USER</span>
          </div>
          <el-icon class="launch-icon"><Plus /></el-icon>
        </button>
      </div>

      <div class="cyber-table-wrapper card-content" v-loading="loading">
        <el-table :data="users" class="cyber-table">
          <el-table-column prop="id" label="ID // 编号" width="100" />
          <el-table-column prop="username" label="登录代号" />
          <el-table-column prop="name" label="真实姓名" />
          <el-table-column prop="role" label="安全级别">
            <template #default="{ row }">
              <span class="role-badge" :class="row.role === 'admin' ? 'admin' : 'doctor'">
                <el-icon class="shield"><Aim v-if="row.role === 'admin'"/><FirstAidKit v-else/></el-icon>
                {{ row.role === 'admin' ? '管理员 (ADMIN)' : '医师 (DOCTOR)' }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="授权日期" />
          <el-table-column label="终端操作" width="220" fixed="right" align="center">
            <template #default="{ row }">
              <div class="action-buttons">
                <button class="action-btn edit" @click="openEditDialog(row)">修改</button>
                <button class="action-btn delete" :disabled="row.role === 'admin'" @click="handleDelete(row)">吊销</button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- 添加/编辑对话框 -->
    <el-dialog 
      v-model="dialogVisible" 
      :show-close="false"
      class="cyber-dialog"
      width="500px"
    >
      <template #header="{ close }">
        <div class="dialog-header">
          <h3><el-icon><Avatar /></el-icon> {{ isEdit ? '修改人员档案 MODIFY' : '新增人员档案 NEW' }}</h3>
          <el-icon class="close-btn" @click="close"><Close /></el-icon>
        </div>
      </template>

      <div class="cyber-form">
        <div class="form-group" v-if="!isEdit">
          <label>登录代号 (USERNAME)</label>
          <div class="cyber-input-wrapper">
            <el-icon class="input-icon"><User /></el-icon>
            <input type="text" v-model="form.username" class="cyber-input" placeholder="输入账号" />
          </div>
        </div>
        <div class="form-group">
          <label>真实姓名 (REAL NAME)</label>
          <div class="cyber-input-wrapper">
            <el-icon class="input-icon"><Postcard /></el-icon>
            <input type="text" v-model="form.name" class="cyber-input" placeholder="输入姓名" />
          </div>
        </div>
        <div class="form-group">
          <label>安全密钥 (PASSWORD)</label>
          <div class="cyber-input-wrapper">
            <el-icon class="input-icon"><Key /></el-icon>
            <input type="password" v-model="form.password" class="cyber-input" :placeholder="isEdit ? '不修改请留空' : '至少6位初始密码'" />
          </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <button class="cyber-btn-outline" @click="dialogVisible = false">取消 CANCEL</button>
          <button class="cyber-btn-primary" @click="handleSubmit" :disabled="submitLoading">
            {{ submitLoading ? '执行中 EXEC...' : '确认执行 EXECUTE' }}
          </button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAdminUsers, addAdminUser, updateAdminUser, deleteAdminUser } from '../api'
import { Cpu, User, Plus, Avatar, Close, Postcard, Key, Aim, FirstAidKit } from '@element-plus/icons-vue'

const users = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const submitLoading = ref(false)
const isEdit = ref(false)
const editId = ref(null)

const form = ref({
  username: '',
  name: '',
  password: ''
})

const fetchUsers = async () => {
  loading.value = true
  try {
    const res = await getAdminUsers()
    users.value = res.users
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const openAddDialog = () => {
  isEdit.value = false
  form.value = { username: '', name: '', password: '' }
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  editId.value = row.id
  form.value = { username: row.username, name: row.name, password: '' }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!form.value.name) {
    ElMessage({ message: '姓名不能为空', type: 'warning', customClass: 'cyber-toast' })
    return
  }
  if (!isEdit.value && (!form.value.username || form.value.password.length < 6)) {
    ElMessage({ message: '账号不能为空，密码至少6位', type: 'warning', customClass: 'cyber-toast' })
    return
  }
  
  submitLoading.value = true
  try {
    if (isEdit.value) {
      await updateAdminUser(editId.value, { name: form.value.name, password: form.value.password })
      ElMessage({ message: '档案更新成功', type: 'success', customClass: 'cyber-toast' })
    } else {
      await addAdminUser(form.value)
      ElMessage({ message: '新增授权成功', type: 'success', customClass: 'cyber-toast' })
    }
    dialogVisible.value = false
    fetchUsers()
  } catch (error) {
    console.error(error)
    ElMessage({ message: error.response?.data?.message || '操作失败', type: 'error', customClass: 'cyber-toast' })
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确认吊销人员 ${row.username} 及其所有历史记录吗？此操作不可恢复！`, '高危警告', {
    type: 'warning',
    confirmButtonText: '确认吊销',
    cancelButtonText: '取消',
    customClass: 'cyber-msgbox'
  }).then(async () => {
    try {
      await deleteAdminUser(row.id)
      ElMessage({ message: '授权已永久吊销', type: 'success', customClass: 'cyber-toast' })
      fetchUsers()
    } catch (error) {
      console.error(error)
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Rajdhani:wght@400;500;600;700&display=swap');

.admin-page.cyber-theme {
  font-family: 'Rajdhani', sans-serif;
  color: #334155;
  background: transparent;
  max-width: 1200px;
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

/* 仪表盘 */
.admin-dashboard {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 24px;
  padding: 30px;
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  transition: all 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.admin-dashboard:hover {
  border-color: #0ea5e9;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.card-bg-glow {
  position: absolute; top: 0; left: 0; width: 100%; height: 100%;
  background: linear-gradient(135deg, rgba(14, 165, 233, 0.05), transparent);
  opacity: 0; transition: 0.4s;
}
.admin-dashboard:hover .card-bg-glow { opacity: 1; }

.card-border-light {
  position: absolute; top: 0; left: 0; width: 5px; height: 100%;
  background: transparent; transition: 0.4s;
}
.admin-dashboard:hover .card-border-light { background: #0ea5e9; }

.card-content { position: relative; z-index: 2; }

.dashboard-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 24px; padding-bottom: 20px;
  border-bottom: 1px dashed #e2e8f0;
}

.stats-mini .stat-item {
  display: flex; align-items: center; gap: 10px;
  font-size: 16px; color: #1e293b; font-family: 'Orbitron';
}
.stat-item .el-icon { color: #0ea5e9; font-size: 20px; }
.stat-item strong { font-size: 24px; font-weight: 700; color: #0ea5e9; }

.cyber-btn-launch.small {
  height: 44px; padding: 0 24px; margin-top: 0;
}
.cyber-btn-launch {
  height: 56px;
  background: #0ea5e9; border: none; border-radius: 12px;
  position: relative; overflow: hidden; cursor: pointer;
  display: flex; align-items: center; justify-content: center; gap: 12px;
  transition: 0.3s;
}
.cyber-btn-launch .btn-bg {
  position: absolute; top: 0; left: -100%; width: 100%; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: 0.5s;
}
.cyber-btn-launch:hover .btn-bg { left: 100%; }
.cyber-btn-launch:hover { background: #0284c7; }
.cyber-btn-launch .btn-text { font-family: 'Orbitron'; font-size: 14px; color: #ffffff; font-weight: 600; }
.cyber-btn-launch .launch-icon { color: #ffffff; font-size: 18px; }

/* 赛博风格表格 */
.cyber-table-wrapper {
  background: #ffffff;
  border-radius: 16px;
  border: 1px solid #e2e8f0;
  padding: 16px;
}

:deep(.cyber-table) {
  background-color: transparent !important;
  --el-table-border-color: #f1f5f9;
  --el-table-header-bg-color: #f8fafc;
  --el-table-tr-bg-color: transparent;
  color: #334155;
  font-family: 'Rajdhani', sans-serif;
  font-size: 16px;
}
:deep(.cyber-table th.el-table__cell) {
  background-color: #f8fafc !important;
  color: #1e293b;
  font-family: 'Orbitron';
  font-weight: 600;
  border-bottom: 2px solid #e2e8f0 !important;
}
:deep(.cyber-table tr) { transition: all 0.3s ease; }
:deep(.cyber-table tr:hover > td.el-table__cell) {
  background-color: #f0f9ff !important;
}

/* 角色标签 */
.role-badge {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 4px 12px; border-radius: 6px; font-size: 12px; font-family: 'Orbitron';
  border: 1px solid transparent;
}
.role-badge.admin {
  color: #00f2fe; background: rgba(0, 242, 254, 0.1); border-color: rgba(0, 242, 254, 0.3);
  text-shadow: 0 0 5px rgba(0,242,254,0.4);
}
.role-badge.doctor {
  color: #10b981; background: rgba(16, 185, 129, 0.1); border-color: rgba(16, 185, 129, 0.3);
}

/* 按钮组 */
.action-buttons { display: flex; gap: 10px; justify-content: center; }
.action-btn {
  background: transparent; border-radius: 6px; padding: 6px 16px;
  font-family: 'Rajdhani'; font-weight: 600; font-size: 14px; cursor: pointer; transition: 0.3s;
}
.action-btn.edit { border: 1px solid #00f2fe; color: #00f2fe; }
.action-btn.edit:hover { background: rgba(0,242,254,0.1); box-shadow: 0 0 10px rgba(0,242,254,0.4); }
.action-btn.delete { border: 1px solid #ef4444; color: #ef4444; }
.action-btn.delete:not(:disabled):hover { background: rgba(239, 68, 68, 0.2); box-shadow: 0 0 15px rgba(239,68,68,0.5); }
.action-btn.delete:disabled { opacity: 0.3; cursor: not-allowed; border-color: #64748b; color: #64748b; }

/* 弹窗 (Dialog overrides handled partially by global if possible, but localized here) */
:deep(.cyber-dialog) {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}
:deep(.cyber-dialog .el-dialog__header) { padding: 0; }
:deep(.cyber-dialog .el-dialog__body) { padding: 24px 30px; }
:deep(.cyber-dialog .el-dialog__footer) { padding: 0; }

.dialog-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 20px 30px; border-bottom: 1px solid #e2e8f0;
  background: #f8fafc;
}
.dialog-header h3 { margin: 0; color: #0ea5e9; display: flex; align-items: center; gap: 10px; font-family: 'Orbitron'; font-size: 18px; }
.close-btn { color: #64748b; font-size: 20px; cursor: pointer; transition: 0.3s; }
.close-btn:hover { color: #ef4444; transform: rotate(90deg); }

.cyber-form { display: flex; flex-direction: column; gap: 20px; }
.form-group { display: flex; flex-direction: column; gap: 8px; }
.form-group label { font-size: 12px; color: #64748b; font-family: 'Orbitron'; }
.cyber-input-wrapper { position: relative; display: flex; align-items: center; }
.input-icon { position: absolute; left: 16px; color: #0ea5e9; font-size: 18px; z-index: 2; }
.cyber-input {
  width: 100%; height: 50px; background: #ffffff; border: 1px solid #cbd5e1;
  border-radius: 12px; padding: 0 16px 0 46px; color: #1e293b; font-family: 'Rajdhani'; font-size: 16px; font-weight: 500;
  outline: none; transition: 0.3s;
}
.cyber-input::placeholder { color: #94a3b8; }
.cyber-input:focus { border-color: #0ea5e9; background: #f0f9ff; }

.dialog-footer { display: flex; justify-content: flex-end; gap: 16px; padding: 20px 30px; border-top: 1px solid #e2e8f0; }
.cyber-btn-outline {
  height: 44px; padding: 0 24px; background: transparent; border: 1px solid #94a3b8; color: #94a3b8; border-radius: 8px;
  font-family: 'Orbitron'; cursor: pointer; transition: 0.3s; font-weight: 600;
}
.cyber-btn-outline:hover { border-color: #1e293b; color: #1e293b; }
.cyber-btn-primary {
  height: 44px; padding: 0 24px; background: #0ea5e9; border: none; color: #ffffff; border-radius: 8px;
  font-family: 'Orbitron'; cursor: pointer; transition: 0.3s; font-weight: 600;
}
.cyber-btn-primary:hover:not(:disabled) { background: #0284c7; }
.cyber-btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
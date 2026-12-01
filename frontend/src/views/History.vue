<template>
  <div class="history-page cyber-theme">
    <!-- 外层：历史记录列表 -->
    <div v-if="!detailMode" class="list-view">
      <!-- 顶部全息标题 -->
      <div class="hologram-header">
        <div class="hologram-line"></div>
        <div class="header-inner">
          <div class="icon-pulse-wrapper">
            <el-icon class="header-icon"><Clock /></el-icon>
          </div>
          <div class="title-group">
            <h2 class="cyber-title">历史 <span>分析</span> 档案</h2>
            <p class="cyber-subtitle">Historical Segmentation Records</p>
          </div>
        </div>
        <div class="hologram-line right"></div>
      </div>

      <!-- 统计卡片 HUD -->
      <div class="stats-section">
        <div class="stat-hud">
          <div class="hud-circle cyan">
            <svg viewBox="0 0 36 36"><path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /><path class="circle-fg cyan-stroke" stroke-dasharray="100, 100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /></svg>
            <div class="hud-icon"><el-icon><Document /></el-icon></div>
          </div>
          <div class="stat-info">
            <span class="stat-label">总处理档案</span>
            <span class="stat-value cyan glow-text">{{ total }}</span>
          </div>
        </div>
        
        <div class="stat-hud">
          <div class="hud-circle purple">
            <svg viewBox="0 0 36 36"><path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /><path class="circle-fg purple-stroke" stroke-dasharray="80, 100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /></svg>
            <div class="hud-icon"><el-icon><Calendar /></el-icon></div>
          </div>
          <div class="stat-info">
            <span class="stat-label">今日分析量</span>
            <span class="stat-value purple glow-text">{{ todayCount }}</span>
          </div>
        </div>
      </div>

      <!-- 历史记录卡片列表 -->
      <div class="records-list" v-loading="loading">
        <div
          v-for="(row, index) in records"
          :key="row.id"
          class="cyber-record-card"
          @click="enterDetail(row)"
        >
          <div class="card-bg-glow"></div>
          <div class="card-border-light"></div>
          
          <div class="record-number">#00{{ (page - 1) * perPage + index + 1 }}</div>
          
          <div class="record-images">
            <div class="record-image">
              <el-image :src="getFullUrl(row.original_image)" fit="cover" />
            </div>
            <div class="arrow-icon pulse">
              <el-icon><ArrowRight /></el-icon>
            </div>
            <div class="record-image highlight">
              <el-image :src="getFullUrl(row.result_image)" fit="cover" />
            </div>
          </div>
          
          <div class="record-info">
            <div class="metrics-mini" v-if="row.fractal_dim !== null">
              <span class="metric-badge">密度 {{ row.vessel_density }}%</span>
              <span class="metric-badge purple">复杂度 {{ row.fractal_dim }}</span>
            </div>
            <div class="time-cell">
              <el-icon><Timer /></el-icon>
              <span>{{ formatDate(row.created_at) }}</span>
            </div>
            
            <div class="record-actions" @click.stop>
              <el-button class="cyber-btn-delete" size="small" @click.stop="deleteRecord(row)">
                <el-icon><Delete /></el-icon> 销毁档案
              </el-button>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 空状态 -->
      <div v-if="records.length === 0 && !loading" class="cyber-empty-state">
        <el-icon :size="64" class="empty-icon glow"><DocumentDelete /></el-icon>
        <p class="glitch" data-text="尚未检索到分析数据">尚未检索到分析数据</p>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper cyber-pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="perPage"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </div>

    <!-- 内层：详情展示 -->
    <div v-else class="detail-view">
      <div class="detail-header">
        <button class="cyber-back-btn" @click="backToList">
          <el-icon><ArrowLeft /></el-icon>
          <span>返回档案库</span>
        </button>
        
        <div class="detail-title">
          <span class="detail-name scan-id">SCAN ID // {{ selectedRecord?.id }}</span>
          <span class="detail-time">生成时间: {{ formatDate(selectedRecord?.created_at) }}</span>
        </div>
      </div>

      <div class="report-header">
        <div class="report-title">
          <div class="icon-box"><el-icon><DataAnalysis /></el-icon></div>
          <h3>临床分析影像档案</h3>
        </div>
        <!-- 展示方式切换 -->
        <div class="view-toggle cyber-toggle">
          <el-radio-group v-model="detailViewMode" size="small">
            <el-radio-button label="triple"><el-icon><Grid /></el-icon> 矩阵视图</el-radio-button>
            <el-radio-button label="slider"><el-icon><Switch /></el-icon> 对比视图</el-radio-button>
            <el-radio-button label="overlay"><el-icon><MagicStick /></el-icon> 叠加视图</el-radio-button>
          </el-radio-group>
        </div>
      </div>

      <!-- 展示内容 -->
      <div class="detail-content report-card">
        <div class="report-card-header">
          <span class="scan-id">解析影像档案 // #{{ selectedRecord?.id }}</span>
          <span class="scan-status"><el-icon><SuccessFilled /></el-icon> 提取成功</span>
        </div>

        <!-- 医学客观指标 HUD -->
        <div class="metrics-dashboard" v-if="selectedRecord.fractal_dim !== null">
          <div class="metric-hud">
            <div class="hud-circle cyan">
              <svg viewBox="0 0 36 36"><path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /><path class="circle-fg cyan-stroke" :stroke-dasharray="`${selectedRecord.vessel_density}, 100`" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /></svg>
              <div class="hud-icon"><el-icon><Odometer /></el-icon></div>
            </div>
            <div class="metric-data">
              <span class="m-label">血管密度</span>
              <span class="m-value cyan">{{ selectedRecord.vessel_density }}<small>%</small></span>
            </div>
          </div>
          
          <div class="metric-hud">
            <div class="hud-circle purple">
              <svg viewBox="0 0 36 36"><path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /><path class="circle-fg purple-stroke" stroke-dasharray="75, 100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /></svg>
              <div class="hud-icon"><el-icon><Connection /></el-icon></div>
            </div>
            <div class="metric-data">
              <span class="m-label">分形维数</span>
              <span class="m-value purple">{{ selectedRecord.fractal_dim }}</span>
            </div>
          </div>
          
          <div class="metric-hud">
            <div class="hud-circle orange">
              <svg viewBox="0 0 36 36"><path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /><path class="circle-fg orange-stroke" stroke-dasharray="60, 100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /></svg>
              <div class="hud-icon"><el-icon><DataLine /></el-icon></div>
            </div>
            <div class="metric-data">
              <span class="m-label">平均线径</span>
              <span class="m-value orange">{{ selectedRecord.vessel_width }}<small>px</small></span>
            </div>
          </div>
        </div>
        
        <!-- 三图并排模式 -->
        <div v-if="detailViewMode === 'triple'" class="triple-view">
          <div class="cyber-image-box">
            <div class="image-label">原 图</div>
            <div class="image-wrapper"><img :src="getFullUrl(selectedRecord.original_image)" /></div>
            <div class="corner-tl"></div><div class="corner-br"></div>
          </div>
          <div class="cyber-image-box">
            <div class="image-label">灰度特征</div>
            <div class="image-wrapper"><img :src="getFullUrl(selectedRecord.gray_image)" /></div>
            <div class="corner-tl"></div><div class="corner-br"></div>
          </div>
          <div class="cyber-image-box highlight">
            <div class="image-label pulse-label">血管掩膜</div>
            <div class="image-wrapper"><img :src="getFullUrl(selectedRecord.vessel_only_image || selectedRecord.result_image)" /></div>
            <div class="corner-tl"></div><div class="corner-br"></div>
          </div>
        </div>
        
        <!-- 高亮模式 -->
        <div v-else-if="detailViewMode === 'overlay'" class="overlay-view">
          <div class="cyber-image-box large">
            <div class="image-label">病灶叠加渲染</div>
            <div class="image-wrapper"><img :src="getFullUrl(selectedRecord.overlay_image || selectedRecord.result_image)" /></div>
            <div class="corner-tl"></div><div class="corner-br"></div>
            <div class="overlay-scanline"></div>
          </div>
        </div>
        
        <!-- 对比滑块模式 -->
        <div v-else-if="detailViewMode === 'slider'" class="slider-view cyber-image-box large" style="padding: 0;">
          <div class="corner-tl" style="z-index: 10;"></div><div class="corner-br" style="z-index: 10;"></div>
          <ImageCompareSlider
            :before="getFullUrl(selectedRecord.original_image)"
            :after="getFullUrl(selectedRecord.overlay_image || selectedRecord.result_image)"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getHistory, deleteRecord as deleteRecordApi } from '../api'
import ImageCompareSlider from '../components/ImageCompareSlider.vue'
import { useI18n } from 'vue-i18n'
import { 
  Clock, Document, Calendar, ArrowRight, Timer, Delete,
  DocumentDelete, ArrowLeft, Grid, MagicStick, Switch,
  SuccessFilled, Odometer, Connection, DataLine, DataAnalysis
} from '@element-plus/icons-vue'

const { t } = useI18n()
const loading = ref(false)
const records = ref([])
const page = ref(1)
const perPage = ref(10)
const total = ref(0)
const detailMode = ref(false)
const selectedRecord = ref(null)
const detailViewMode = ref('triple')

const todayCount = computed(() => {
  const today = new Date().toDateString()
  return records.value.filter(r => new Date(r.created_at).toDateString() === today).length
})

const getFullUrl = (path) => {
  if (!path) return ''
  return `http://localhost:5000${path}`
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

const fetchHistory = async () => {
  loading.value = true
  try {
    const res = await getHistory({
      page: page.value,
      per_page: perPage.value
    })
    records.value = res.records
    total.value = res.total
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (size) => {
  perPage.value = size
  page.value = 1
  fetchHistory()
}

const handlePageChange = (p) => {
  page.value = p
  fetchHistory()
}

const enterDetail = (row) => {
  selectedRecord.value = row
  detailViewMode.value = 'triple'
  detailMode.value = true
}

const backToList = () => {
  detailMode.value = false
  selectedRecord.value = null
}

const deleteRecord = async (row) => {
  try {
    await ElMessageBox.confirm('确定要销毁该分析档案吗？此操作不可逆！', '警告', {
      confirmButtonText: '确认销毁',
      cancelButtonText: '取消',
      type: 'warning',
      customClass: 'cyber-msgbox'
    })
    
    await deleteRecordApi(row.id)
    ElMessage({ message: '档案已安全销毁', type: 'success', customClass: 'cyber-toast' })
    fetchHistory()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

onMounted(() => {
  fetchHistory()
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Rajdhani:wght@400;500;600;700&display=swap');

.history-page.cyber-theme {
  font-family: 'Rajdhani', sans-serif;
  color: #334155;
  background: transparent;
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 40px 60px;
}

h1, h2, h3, h4, .cyber-title, .scan-id {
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

/* 统计 HUD */
.stats-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 30px;
  margin-bottom: 40px;
}

.stat-hud {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.stat-hud:hover {
  transform: translateY(-4px);
  border-color: #0ea5e9;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}

.hud-circle { width: 60px; height: 60px; position: relative; }
.hud-circle svg { width: 100%; height: 100%; transform: rotate(-90deg); }
.circle-bg { fill: none; stroke: #f1f5f9; stroke-width: 3; }
.circle-fg { fill: none; stroke-width: 3; stroke-linecap: round; }
.cyan-stroke { stroke: #0ea5e9; }
.purple-stroke { stroke: #8b5cf6; }
.orange-stroke { stroke: #f59e0b; }
.hud-icon { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); font-size: 22px; }
.hud-circle.cyan { color: #0ea5e9; }
.hud-circle.purple { color: #8b5cf6; }
.hud-circle.orange { color: #f59e0b; }

.stat-info { display: flex; flex-direction: column; }
.stat-label { font-size: 14px; color: #64748b; letter-spacing: 1px; margin-bottom: 4px; }
.stat-value { font-size: 32px; font-weight: 700; font-family: 'Orbitron'; line-height: 1; }
.stat-value.cyan { color: #0ea5e9; }
.stat-value.purple { color: #8b5cf6; }

/* 档案列表 */
.records-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-bottom: 40px;
}

.cyber-record-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 24px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.2, 0.8, 0.2, 1);
}

.cyber-record-card:hover {
  border-color: #0ea5e9;
  transform: translateX(10px);
  box-shadow: 0 4px 12px rgba(14, 165, 233, 0.1);
}

.card-bg-glow {
  position: absolute; top: 0; left: 0; width: 100%; height: 100%;
  background: linear-gradient(90deg, rgba(14, 165, 233, 0.05), transparent);
  opacity: 0; transition: 0.4s;
}
.cyber-record-card:hover .card-bg-glow { opacity: 1; }

.card-border-light {
  position: absolute; top: 0; left: 0; width: 4px; height: 100%;
  background: transparent; transition: 0.4s;
}
.cyber-record-card:hover .card-border-light { background: #0ea5e9; }

.record-number {
  width: 50px; height: 50px;
  display: flex; align-items: center; justify-content: center;
  background: #f1f5f9;
  border-radius: 10px; color: #1e293b;
  font-family: 'Orbitron'; font-size: 14px; font-weight: 600;
  transition: 0.4s; z-index: 1;
}
.cyber-record-card:hover .record-number { background: #0ea5e9; color: #fff; }

.record-images { display: flex; align-items: center; gap: 20px; flex: 1; z-index: 1; }
.record-image {
  width: 120px; height: 90px;
  border-radius: 8px; overflow: hidden;
  border: 1px solid #e2e8f0;
}
.record-image.highlight { width: 180px; border-color: rgba(14, 165, 233, 0.3); }
.record-image :deep(.el-image) { width: 100%; height: 100%; }
.record-image :deep(.el-image__inner) { width: 100%; height: 100%; object-fit: cover; }
.arrow-icon { color: #cbd5e1; font-size: 24px; transition: 0.4s; }
.cyber-record-card:hover .arrow-icon { color: #0ea5e9; transform: scale(1.2); }

.record-info {
  display: flex; flex-direction: column; align-items: flex-end; gap: 12px; z-index: 1;
}
.metrics-mini { display: flex; gap: 8px; }
.metric-badge { background: #f0f9ff; color: #0ea5e9; padding: 4px 8px; border-radius: 4px; font-size: 11px; border: 1px solid #bae6fd; }
.metric-badge.purple { background: #f5f3ff; color: #8b5cf6; border-color: #ddd6fe; }

.time-cell { display: flex; align-items: center; gap: 8px; color: #64748b; font-size: 13px; font-family: 'Orbitron'; }
.time-cell .el-icon { color: #0ea5e9; }

.cyber-btn-delete {
  background: transparent; border: 1px solid #ef4444; color: #ef4444; border-radius: 6px;
  font-family: 'Rajdhani'; font-weight: 600; font-size: 12px; transition: 0.3s;
}
.cyber-btn-delete:hover { background: #fef2f2; }

/* 空状态 */
.cyber-empty-state { text-align: center; padding: 80px 20px; }
.empty-icon { color: #cbd5e1; margin-bottom: 20px; }
.cyber-empty-state .glitch { font-size: 24px; color: #64748b; letter-spacing: 2px; }

/* 分页 */
.cyber-pagination { display: flex; justify-content: flex-end; margin-top: 30px; }
:deep(.el-pagination) { --el-pagination-button-bg-color: #f8fafc; --el-pagination-hover-color: #0ea5e9; }
:deep(.el-pagination .el-pagination__total), :deep(.el-pagination .el-pagination__sizes) { color: #64748b; font-family: 'Orbitron'; }
:deep(.el-pagination .btn-prev), :deep(.el-pagination .btn-next), :deep(.el-pagination .number) { background: #ffffff; color: #334155; border: 1px solid #e2e8f0; border-radius: 6px; margin: 0 4px; }
:deep(.el-pagination .number.is-active) { background: #f0f9ff; border-color: #0ea5e9; color: #0ea5e9; }

/* 详情展示区域 */
.detail-view { animation: fadeIn 0.4s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }

.detail-header { display: flex; align-items: center; gap: 24px; margin-bottom: 30px; }
.cyber-back-btn {
  background: #f0f9ff; border: 1px solid #0ea5e9; color: #0ea5e9;
  border-radius: 8px; padding: 10px 24px; display: flex; align-items: center; gap: 8px;
  font-family: 'Rajdhani'; font-weight: 600; font-size: 14px; cursor: pointer; transition: 0.3s;
}
.cyber-back-btn:hover { background: #0ea5e9; color: #fff; }
.detail-title { display: flex; flex-direction: column; }
.detail-name { color: #1e293b; font-size: 20px; font-weight: 700; margin-bottom: 4px; }
.detail-time { color: #64748b; font-size: 12px; font-family: 'Orbitron'; }

.report-header {
  display: flex; justify-content: space-between; align-items: center;
  background: #ffffff; border: 1px solid #e2e8f0;
  padding: 16px 24px; border-radius: 12px; margin-bottom: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}
.report-title { display: flex; align-items: center; gap: 16px; }
.report-title .icon-box {
  width: 40px; height: 40px; background: #f0f9ff; border: 1px solid #0ea5e9;
  display: flex; align-items: center; justify-content: center; color: #0ea5e9; font-size: 20px; border-radius: 8px;
}
.report-title h3 { margin: 0; color: #1e293b; font-size: 20px; }

.cyber-toggle :deep(.el-radio-button__inner) {
  background: #f8fafc; border: 1px solid #e2e8f0; color: #64748b;
  font-family: 'Orbitron'; font-size: 12px;
}
.cyber-toggle :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
  background: #f0f9ff; border-color: #0ea5e9; color: #0ea5e9;
}

.report-card {
  background: #ffffff; border: 1px solid #e2e8f0;
  border-radius: 16px; padding: 30px; position: relative;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
}
.report-card::before { content: ''; position: absolute; top: 0; left: 20px; width: 60px; height: 3px; background: #0ea5e9; }

.report-card-header {
  display: flex; align-items: center; gap: 20px; margin-bottom: 24px; padding-bottom: 16px;
  border-bottom: 1px dashed #e2e8f0;
}
.scan-status { color: #10b981; display: flex; align-items: center; gap: 6px; font-family: 'Orbitron'; font-size: 12px; }

/* 指标 HUD */
.metrics-dashboard {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 30px;
}
.metric-hud {
  display: flex; align-items: center; gap: 20px;
  background: #f8fafc; border-radius: 12px; padding: 16px;
  border: 1px solid #e2e8f0;
}
.metric-data { display: flex; flex-direction: column; }
.m-label { font-size: 11px; color: #64748b; font-family: 'Orbitron'; letter-spacing: 1px; margin-bottom: 4px; }
.m-value { font-size: 24px; font-weight: 700; font-family: 'Rajdhani'; line-height: 1; }
.m-value.cyan { color: #0ea5e9; }
.m-value.purple { color: #8b5cf6; }
.m-value.orange { color: #f59e0b; }

/* 图像展示 */
.triple-view { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
.cyber-image-box {
  position: relative; background: #f1f5f9; border-radius: 8px; padding: 4px;
  border: 1px solid #e2e8f0;
}
.cyber-image-box.highlight { border-color: #0ea5e9; }
.image-wrapper { border-radius: 4px; overflow: hidden; }
.image-wrapper img { width: 100%; height: auto; display: block; transition: 0.5s; object-fit: contain; }
.cyber-image-box:hover .image-wrapper img { transform: scale(1.03); }
.image-label {
  position: absolute; top: 12px; left: 12px; z-index: 5;
  background: rgba(255, 255, 255, 0.9); color: #1e293b; padding: 4px 12px; border-radius: 4px;
  font-family: 'Orbitron'; font-size: 10px; letter-spacing: 1px;
  border: 1px solid #e2e8f0;
}
.pulse-label { border-color: #0ea5e9; color: #0ea5e9; }

.corner-tl, .corner-br { position: absolute; width: 15px; height: 15px; pointer-events: none; }
.corner-tl { top: -1px; left: -1px; border-top: 2px solid #0ea5e9; border-left: 2px solid #0ea5e9; }
.corner-br { bottom: -1px; right: -1px; border-bottom: 2px solid #0ea5e9; border-right: 2px solid #0ea5e9; }

.overlay-view { display: flex; justify-content: center; }
.cyber-image-box.large { max-width: 800px; width: 100%; }

.overlay-scanline {
  position: absolute; top: 0; left: 0; width: 100%; height: 5px;
  background: rgba(0,242,254,0.5); box-shadow: 0 0 15px #00f2fe;
  animation: scanline 4s linear infinite; pointer-events: none; z-index: 10;
}
@keyframes scanline { 0% { top: 0; opacity: 0; } 10% { opacity: 1; } 90% { opacity: 1; } 100% { top: 100%; opacity: 0; } }

/* 响应式 */
@media (max-width: 1024px) {
  .cyber-record-card { flex-direction: column; align-items: flex-start; }
  .record-info { flex-direction: row; align-items: center; width: 100%; justify-content: space-between; }
  .triple-view { grid-template-columns: 1fr; }
}
</style>
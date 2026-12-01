<template>
  <div class="predict-page cyber-theme">
    <!-- 顶部全息标题 -->
    <div class="hologram-header">
      <div class="hologram-line"></div>
      <div class="header-inner">
        <div class="icon-pulse-wrapper">
          <el-icon class="header-icon"><Odometer /></el-icon>
        </div>
        <div class="title-group">
          <h2 class="cyber-title">视网膜 <span>智能</span> 扫描仪</h2>
          <p class="cyber-subtitle">Advanced Deep Learning Segmentation Terminal</p>
        </div>
      </div>
      <div class="hologram-line right"></div>
    </div>

    <div class="dashboard-grid">
      <!-- 左侧：模型选择阵列 (AI Engine Matrix) -->
      <div class="dashboard-panel model-matrix">
        <div class="panel-header">
          <div class="header-tab">
            <el-icon><Cpu /></el-icon>
            <h3>核心算法引擎</h3>
          </div>
          <div class="status-dot blinking"></div>
        </div>
        
        <div class="model-cards-vertical">
          <div 
            v-for="model in modelOptions" 
            :key="model.id"
            class="cyber-card" 
            :class="{ active: selectedModel === model.id }"
            @click="selectedModel = model.id"
          >
            <div class="card-bg-glow"></div>
            <div class="card-border-light"></div>
            <div class="card-content">
              <div class="model-icon-hex">
                <el-icon><component :is="model.icon" /></el-icon>
              </div>
              <div class="model-details">
                <h4 class="model-name">{{ model.name }}</h4>
                <p class="model-desc">{{ model.desc }}</p>
                <div class="cyber-tags">
                  <span class="cyber-tag">{{ model.tag1 }}</span>
                  <span class="cyber-tag">{{ model.tag2 }}</span>
                </div>
              </div>
              <div class="active-indicator" v-if="selectedModel === model.id">
                <div class="radar-sweep-small"></div>
                <el-icon class="active-check"><Check /></el-icon>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：雷达上传终端 -->
      <div class="dashboard-panel upload-terminal">
        <div class="panel-header">
          <div class="header-tab cyan">
            <el-icon><UploadFilled /></el-icon>
            <h3>图像输入终端</h3>
          </div>
          <div class="status-text" :class="{ 'ready': fileList.length > 0 }">
            {{ fileList.length > 0 ? '就绪' : '待机中' }}
          </div>
        </div>
        
        <div class="upload-radar-container" :class="{ 'has-files': fileList.length > 0 }">
          <el-upload
            ref="uploadRef"
            action="#"
            :auto-upload="false"
            :on-change="handleFileChange"
            :on-remove="handleFileRemove"
            :file-list="fileList"
            :limit="10"
            multiple
            drag
            accept=".jpg,.jpeg,.png,.gif,.tif,.tiff"
            class="cyber-upload"
          >
            <div class="radar-display">
              <div class="radar-grid"></div>
              <div class="radar-dots" v-if="fileList.length > 0">
                <span v-for="n in Math.min(fileList.length, 5)" :key="n" class="dot" :style="`top: ${Math.random()*60+20}%; left: ${Math.random()*60+20}%`"></span>
              </div>
              <el-icon class="radar-center-icon"><Aim /></el-icon>
            </div>
            
            <div class="upload-text">
              <h3 class="glitch-hover" data-text="等待目标影像接入">等待目标影像接入</h3>
              <p>拖拽或点击此处上传眼底图像</p>
              <div class="format-badges">
                <span>RAW</span><span>TIF</span><span>PNG</span><span>JPG</span>
              </div>
            </div>
          </el-upload>
        </div>

        <div class="action-dock">
          <div class="file-summary" v-if="fileList.length > 0">
            <span class="file-count"><el-icon><Picture /></el-icon> 已捕获目标: {{ fileList.length }}</span>
            <el-button class="cyber-btn-outline" size="small" @click="clearFiles" :disabled="predicting">中止</el-button>
          </div>
          
          <button 
            class="cyber-btn-launch" 
            :class="{ 'is-loading': predicting, 'disabled': fileList.length === 0 }"
            @click="startPredict"
            :disabled="fileList.length === 0"
          >
            <div class="btn-bg"></div>
            <div class="btn-text">
              <span v-if="!predicting">启动智能分割</span>
              <span v-else class="processing-text">解析中 {{ progressPercent.toFixed(0) }}%</span>
            </div>
            <el-icon class="launch-icon" v-if="!predicting"><VideoPlay /></el-icon>
            <el-icon class="launch-icon is-spinning" v-else><Loading /></el-icon>
          </button>
          
          <!-- 全息进度条 -->
          <div class="cyber-progress-container" v-if="predicting">
            <div class="cyber-progress-bar">
              <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
              <div class="progress-glow" :style="{ left: progressPercent + '%' }"></div>
            </div>
            <div class="progress-info">
              <span class="provider" style="font-size: 14px">正在使用 <strong class="cyan glow-text" style="font-size: 16px; margin: 0 4px; border-bottom: 2px solid #00f2fe;">{{ activeModelName }}</strong> 解析图像</span>
              <span class="eta">剩余时间: {{ estimatedTime }} 秒</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 结果展示：临床报告样式 -->
    <div class="results-section" v-if="results.length > 0" id="results-anchor">
      <div class="report-header">
        <div class="report-title">
          <div class="icon-box"><el-icon><DataAnalysis /></el-icon></div>
          <h3>临床智能分析报告</h3>
        </div>
        <div class="view-toggle cyber-toggle">
          <el-radio-group v-model="viewMode" size="small">
            <el-radio-button label="triple"><el-icon><Grid /></el-icon> 矩阵视图</el-radio-button>
            <el-radio-button label="slider"><el-icon><Switch /></el-icon> 对比视图</el-radio-button>
            <el-radio-button label="overlay"><el-icon><MagicStick /></el-icon> 叠加视图</el-radio-button>
          </el-radio-group>
        </div>
      </div>
      
      <div class="results-grid">
        <div v-for="(item, index) in results" :key="index" class="report-card">
          <div class="report-card-header">
            <span class="scan-id">扫描编号 // #00{{ index + 1 }}</span>
            <span class="scan-name">{{ item.name }}</span>
            <span class="scan-status"><el-icon><SuccessFilled /></el-icon> 解析成功</span>
          </div>
          
          <!-- 医学客观指标 HUD -->
          <div class="metrics-dashboard" v-if="item.fractal_dim !== null">
            <div class="metric-hud">
              <div class="hud-circle cyan">
                <svg viewBox="0 0 36 36"><path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /><path class="circle-fg cyan-stroke" :stroke-dasharray="`${item.vessel_density}, 100`" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /></svg>
                <div class="hud-icon"><el-icon><Odometer /></el-icon></div>
              </div>
              <div class="metric-data">
                <span class="m-label">血管密度</span>
                <span class="m-value cyan">{{ item.vessel_density }}<small>%</small></span>
              </div>
            </div>
            
            <div class="metric-hud">
              <div class="hud-circle purple">
                <svg viewBox="0 0 36 36"><path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /><path class="circle-fg purple-stroke" stroke-dasharray="75, 100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /></svg>
                <div class="hud-icon"><el-icon><Connection /></el-icon></div>
              </div>
              <div class="metric-data">
                <span class="m-label">分形维数</span>
                <span class="m-value purple">{{ item.fractal_dim }}</span>
              </div>
            </div>
            
            <div class="metric-hud">
              <div class="hud-circle orange">
                <svg viewBox="0 0 36 36"><path class="circle-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /><path class="circle-fg orange-stroke" stroke-dasharray="60, 100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" /></svg>
                <div class="hud-icon"><el-icon><DataLine /></el-icon></div>
              </div>
              <div class="metric-data">
                <span class="m-label">平均线径</span>
                <span class="m-value orange">{{ item.vessel_width }}<small>px</small></span>
              </div>
            </div>
          </div>
          
          <!-- 三图并排模式 -->
          <div v-if="viewMode === 'triple'" class="triple-view">
            <div class="cyber-image-box">
              <div class="image-label">原 图</div>
              <div class="image-wrapper"><img :src="getFullUrl(item.original_image)" /></div>
              <div class="corner-tl"></div><div class="corner-br"></div>
            </div>
            <div class="cyber-image-box">
              <div class="image-label">灰度特征</div>
              <div class="image-wrapper"><img :src="getFullUrl(item.gray_image)" /></div>
              <div class="corner-tl"></div><div class="corner-br"></div>
            </div>
            <div class="cyber-image-box highlight">
              <div class="image-label pulse-label">血管掩膜</div>
              <div class="image-wrapper"><img :src="getFullUrl(item.vessel_only_image)" /></div>
              <div class="corner-tl"></div><div class="corner-br"></div>
            </div>
          </div>
          
          <!-- 高亮模式 -->
          <div v-else-if="viewMode === 'overlay'" class="overlay-view">
            <div class="cyber-image-box large">
              <div class="image-label">病灶叠加渲染</div>
              <div class="image-wrapper"><img :src="getFullUrl(item.overlay_image || item.result_image)" /></div>
              <div class="corner-tl"></div><div class="corner-br"></div>
              <div class="overlay-scanline"></div>
            </div>
          </div>
          
          <!-- 对比滑块模式 -->
          <div v-else-if="viewMode === 'slider'" class="slider-view cyber-image-box large" style="padding: 0;">
            <div class="corner-tl" style="z-index: 10;"></div><div class="corner-br" style="z-index: 10;"></div>
            <ImageCompareSlider
              :before="getFullUrl(item.original_image)"
              :after="getFullUrl(item.overlay_image || item.result_image)"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { predictBatch } from '../api'
import ImageCompareSlider from '../components/ImageCompareSlider.vue'
import { 
  UploadFilled, Aim, Cpu, Connection, 
  VideoPlay, Loading, Check, Picture, Odometer,
  DataAnalysis, Grid, Switch, MagicStick, SuccessFilled, DataLine
} from '@element-plus/icons-vue'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const uploadRef = ref()
const fileList = ref([])
const predicting = ref(false)
const results = ref([])
const viewMode = ref('triple')
const progressPercent = ref(0)
const processedCount = ref(0)
const selectedModel = ref('unet')
const estimatedTime = ref(0)

const modelOptions = [
  {
    id: 'unet',
    name: '经典 U-Net',
    icon: 'Cpu',
    desc: '标准的视网膜血管分割模型，推理速度极快。适用于常规对比度且血管特征明显的健康眼底图像。',
    tag1: '极速计算',
    tag2: '常规眼底影像'
  },
  {
    id: 'attention_unet',
    name: 'Attention U-Net',
    icon: 'Aim',
    desc: '引入注意力门控机制(Attention Gate)，能有效抑制背景噪点。适用于微小血管较多或有病灶干扰的复杂图像。',
    tag1: '噪点抑制',
    tag2: '微血管敏感'
  },
  {
    id: 'resunet',
    name: 'Res U-Net',
    icon: 'Connection',
    desc: '编码解码器增加残差连接结构，保留更多深层细节特征。适用于整体亮度不均或细节容易丢失的模糊图像。',
    tag1: '深层特征保留',
    tag2: '模糊影像复原'
  }
]

const activeModelObj = computed(() => modelOptions.find(m => m.id === selectedModel.value))
const activeModelName = computed(() => activeModelObj.value?.name || 'AI ENGINE')

const handleFileChange = (file, files) => {
  fileList.value = files
}

const handleFileRemove = (file, files) => {
  fileList.value = files
}

const clearFiles = () => {
  fileList.value = []
  results.value = []
  uploadRef.value?.clearFiles()
}

const startPredict = async () => {
  if (fileList.value.length === 0) return
  
  predicting.value = true
  results.value = []
  progressPercent.value = 0
  processedCount.value = 0
  estimatedTime.value = fileList.value.length * 2
  
  const formData = new FormData()
  fileList.value.forEach(file => {
    formData.append('images', file.raw)
  })
  formData.append('model_type', selectedModel.value)
  
  const timeInterval = setInterval(() => {
    if (estimatedTime.value > 0) estimatedTime.value -= 1
  }, 1000)
  
  const progressInterval = setInterval(() => {
    if (progressPercent.value < 90) {
      progressPercent.value += Math.random() * 8
      processedCount.value = Math.floor((progressPercent.value / 100) * fileList.value.length)
    }
  }, 400)
  
  try {
    const res = await predictBatch(formData)
    clearInterval(progressInterval)
    progressPercent.value = 100
    processedCount.value = fileList.value.length
    
    results.value = res.results.map((item, index) => ({
      ...item,
      name: fileList.value[index]?.name || `SCAN_TGT_${index + 1}`
    }))
    
    ElMessage({
      message: '智能分割完成，临床数据已生成',
      type: 'success',
      customClass: 'cyber-toast'
    })

    nextTick(() => {
      document.getElementById('results-anchor')?.scrollIntoView({ behavior: 'smooth' })
    })

  } catch (error) {
    clearInterval(progressInterval)
    console.error(error)
    ElMessage.error('系统错误：解析失败')
  } finally {
    clearInterval(timeInterval)
    predicting.value = false
  }
}

const getFullUrl = (path) => {
  if (!path) return ''
  return `http://localhost:5000${path}`
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Rajdhani:wght@400;500;600;700&display=swap');

/* 全局与变量 */
.predict-page.cyber-theme {
  font-family: 'Rajdhani', sans-serif;
  color: #334155;
  background: #ffffff; /* 改为白色背景 */
  min-height: 100vh;
  padding: 20px 40px 60px;
  position: relative;
  overflow-x: hidden;
}

.predict-page.cyber-theme::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: 
    linear-gradient(rgba(0, 242, 254, 0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 242, 254, 0.05) 1px, transparent 1px);
  background-size: 30px 30px;
  pointer-events: none;
  z-index: 0;
}

h1, h2, h3, h4, .cyber-title, .btn-text, .scan-id {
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

/* 仪表盘网格 */
.dashboard-grid {
  display: grid;
  grid-template-columns: 350px 1fr;
  gap: 30px;
  margin-bottom: 40px;
  position: relative;
  z-index: 10;
}

/* 面板通用 */
.dashboard-panel {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  position: relative;
}
.panel-header {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 24px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  padding-bottom: 12px;
}
.header-tab {
  display: flex; align-items: center; gap: 10px;
  color: #8b5cf6;
}
.header-tab.cyan { color: #0ea5e9; }
.header-tab h3 { font-size: 16px; margin: 0; color: #1e293b; }
.status-dot { width: 8px; height: 8px; background: #a855f7; border-radius: 50%; box-shadow: 0 0 10px #a855f7; }
.status-dot.blinking { animation: blink 1.5s infinite; }
@keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
.status-text { font-family: 'Orbitron'; font-size: 12px; color: #94a3b8; letter-spacing: 1px; }
.status-text.ready { color: #0ea5e9; text-shadow: none; }

/* 左侧：模型卡片 */
.model-cards-vertical { display: flex; flex-direction: column; gap: 16px; }
.cyber-card {
  position: relative;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
  overflow: hidden;
}
.cyber-card:hover { border-color: #8b5cf6; transform: translateX(5px); }
.cyber-card.active {
  background: #f5f3ff;
  border-color: #8b5cf6;
  box-shadow: 0 4px 12px rgba(139, 92, 246, 0.1);
}
.card-border-light {
  position: absolute; top: 0; left: 0; width: 4px; height: 100%;
  background: transparent; transition: 0.3s;
}
.cyber-card.active .card-border-light { background: #8b5cf6; }
.card-content { display: flex; gap: 16px; position: relative; z-index: 2; }
.model-icon-hex {
  width: 48px; height: 48px;
  background: #e2e8f0;
  clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
  display: flex; align-items: center; justify-content: center;
  font-size: 24px; color: #64748b; transition: 0.3s;
}
.cyber-card.active .model-icon-hex { background: #8b5cf6; color: #fff; }
.model-details { flex: 1; }
.model-name { margin: 0 0 6px; font-size: 16px; color: #1e293b; }
.cyber-card.active .model-name { color: #7c3aed; }
.model-desc { font-size: 12px; color: #64748b; line-height: 1.4; margin-bottom: 12px; }
.cyber-tags { display: flex; gap: 6px; flex-wrap: wrap; }
.cyber-tag {
  font-size: 10px; padding: 2px 6px; border-radius: 4px;
  background: #f1f5f9; color: #475569; border: 1px solid #e2e8f0;
}
.cyber-card.active .cyber-tag { border-color: #ddd6fe; color: #6d28d9; }
.active-indicator { position: absolute; right: 0; top: 0; font-size: 20px; color: #8b5cf6; }

/* 右侧：雷达上传区 */
.upload-terminal { display: flex; flex-direction: column; }
.upload-radar-container {
  flex: 1; min-height: 300px;
  background: #f8fafc;
  border: 1px dashed #cbd5e1;
  border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  position: relative; transition: 0.3s; overflow: hidden;
}
.upload-radar-container:hover, .upload-radar-container.has-files {
  border-color: #0ea5e9; background: #f0f9ff;
}
:deep(.cyber-upload .el-upload) { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; }
:deep(.cyber-upload .el-upload-dragger) { background: transparent; border: none; padding: 40px; }

.radar-display {
  position: relative; width: 120px; height: 120px; margin: 0 auto 24px;
  border-radius: 50%; border: 1px solid #e2e8f0;
  background: radial-gradient(circle, #f0f9ff 0%, transparent 70%);
}
.radar-grid {
  position: absolute; top: 0; left: 0; right: 0; bottom: 0; border-radius: 50%;
  background: 
    linear-gradient(90deg, transparent 49%, rgba(14, 165, 233, 0.1) 50%, transparent 51%),
    linear-gradient(180deg, transparent 49%, rgba(14, 165, 233, 0.1) 50%, transparent 51%);
}
.radar-center-icon { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); color: #0ea5e9; font-size: 32px; }
.radar-dots .dot {
  position: absolute; width: 4px; height: 4px; background: #fff; border-radius: 50%;
  box-shadow: 0 0 8px #fff, 0 0 12px #00f2fe; animation: flash 2s infinite;
}
@keyframes flash { 0%, 100% { opacity: 0; } 50% { opacity: 1; } }

.upload-text h3 { color: #0ea5e9; font-size: 20px; margin-bottom: 8px; }
.upload-text p { color: #64748b; font-size: 14px; margin-bottom: 16px; }
.format-badges { display: flex; gap: 8px; justify-content: center; }
.format-badges span { background: #f1f5f9; padding: 2px 8px; font-size: 10px; color: #64748b; border-radius: 4px; }

/* 动作停靠栏 */
.action-dock {
  margin-top: 24px;
  background: #f8fafc; border-radius: 12px; padding: 20px;
  border: 1px solid #e2e8f0;
}
.file-summary { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.file-count { color: #0ea5e9; font-family: 'Orbitron'; font-size: 14px; display: flex; align-items: center; gap: 8px; }
.cyber-btn-outline {
  background: transparent; border: 1px solid #ef4444; color: #ef4444; border-radius: 4px;
  font-family: 'Orbitron'; font-size: 12px; transition: 0.3s;
}
.cyber-btn-outline:hover { background: #fef2f2; }

.cyber-btn-launch {
  width: 100%; height: 56px;
  background: #0ea5e9; border: none; border-radius: 8px;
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
.cyber-btn-launch .btn-text { font-family: 'Orbitron'; font-size: 16px; color: #ffffff; font-weight: 600; text-shadow: none; }
.cyber-btn-launch .launch-icon { color: #ffffff; font-size: 20px; }
.is-spinning { animation: spin 1s linear infinite; }

.cyber-progress-container { margin-top: 20px; }
.cyber-progress-bar {
  height: 6px; background: #e2e8f0; border-radius: 3px; position: relative; overflow: visible;
  margin-bottom: 12px;
}
.progress-fill {
  position: absolute; top: 0; left: 0; height: 100%;
  background: #0ea5e9;
  border-radius: 3px; transition: width 0.4s ease;
}
.progress-glow {
  position: absolute; top: -4px; width: 14px; height: 14px;
  background: #ffffff; border-radius: 50%; border: 2px solid #0ea5e9;
  transform: translateX(-50%); transition: left 0.4s ease;
}
.progress-info { display: flex; justify-content: space-between; font-size: 12px; font-family: 'Orbitron'; color: #64748b; }
.progress-info .cyan { color: #0ea5e9; text-shadow: none; }

/* 临床报告展示区 */
.results-section {
  position: relative; z-index: 10; margin-top: 40px;
  animation: slideUp 0.6s cubic-bezier(0.2, 0.8, 0.2, 1);
}
@keyframes slideUp { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: translateY(0); } }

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
  background: #f0f9ff; border-color: #0ea5e9; color: #0ea5e9; box-shadow: none;
}

.results-grid { display: flex; flex-direction: column; gap: 30px; }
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
.scan-id { color: #0ea5e9; font-size: 14px; background: #f0f9ff; padding: 4px 10px; border-radius: 4px; }
.scan-name { color: #1e293b; font-size: 16px; flex: 1; }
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
.hud-circle {
  width: 50px; height: 50px; position: relative;
}
.hud-circle svg { width: 100%; height: 100%; transform: rotate(-90deg); }
.circle-bg { fill: none; stroke: #e2e8f0; stroke-width: 3; }
.circle-fg { fill: none; stroke-width: 3; stroke-linecap: round; }
.cyan-stroke { stroke: #0ea5e9; }
.purple-stroke { stroke: #8b5cf6; }
.orange-stroke { stroke: #f59e0b; }

.hud-icon {
  position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
  font-size: 18px;
}
.hud-circle.cyan { color: #0ea5e9; }
.hud-circle.purple { color: #8b5cf6; }
.hud-circle.orange { color: #f59e0b; }

.metric-data { display: flex; flex-direction: column; }
.m-label { font-size: 11px; color: #64748b; font-family: 'Orbitron'; letter-spacing: 1px; margin-bottom: 4px; }
.m-value { font-size: 24px; font-weight: 700; font-family: 'Rajdhani'; line-height: 1; }
.m-value.cyan { color: #0ea5e9; }
.m-value.purple { color: #8b5cf6; }
.m-value.orange { color: #f59e0b; }
.m-value small { font-size: 14px; opacity: 0.7; margin-left: 2px; }

/* 图像展示 */
.triple-view { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
.cyber-image-box {
  position: relative; background: #f1f5f9; border-radius: 8px; padding: 4px;
  border: 1px solid #e2e8f0;
}
.cyber-image-box.highlight { border-color: #0ea5e9; box-shadow: 0 4px 12px rgba(14, 165, 233, 0.1); }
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
  background: rgba(14, 165, 233, 0.3); box-shadow: 0 0 10px #0ea5e9;
  animation: scanline 4s linear infinite; pointer-events: none; z-index: 10;
}
@keyframes scanline { 0% { top: 0; opacity: 0; } 10% { opacity: 1; } 90% { opacity: 1; } 100% { top: 100%; opacity: 0; } }

/* 滚动条 */
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: #f1f5f9; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #0ea5e9; }
</style>
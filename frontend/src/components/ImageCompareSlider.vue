<template>
  <div class="compare-slider" ref="containerRef">
    <div class="image-wrapper">
      <!-- 原图（底层） -->
      <img :src="before" alt="原图" class="base-image" />
      
      <!-- 分割图（上层，可滑动裁剪） -->
      <div class="overlay-image" :style="{ clipPath: `inset(0 ${100 - sliderPosition}% 0 0)` }">
        <img :src="after" alt="分割结果" />
      </div>
      
      <!-- 滑块控制 -->
      <div class="slider-handle" :style="{ left: `${sliderPosition}%` }" @mousedown="startDrag">
        <div class="slider-line"></div>
        <div class="slider-button">
          <el-icon><ArrowLeft /></el-icon>
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>
      
      <!-- 标签 -->
      <div class="label label-before">原图</div>
      <div class="label label-after">AI分割</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ArrowLeft, ArrowRight } from '@element-plus/icons-vue'

const props = defineProps({
  before: String,
  after: String
})

const containerRef = ref()
const sliderPosition = ref(50)
const isDragging = ref(false)

const startDrag = (e) => {
  isDragging.value = true
  e.preventDefault()
}

const onDrag = (e) => {
  if (!isDragging.value) return
  
  const rect = containerRef.value.getBoundingClientRect()
  const x = e.clientX - rect.left
  const percentage = (x / rect.width) * 100
  sliderPosition.value = Math.max(0, Math.min(100, percentage))
}

const stopDrag = () => {
  isDragging.value = false
}

onMounted(() => {
  document.addEventListener('mousemove', onDrag)
  document.addEventListener('mouseup', stopDrag)
})

onUnmounted(() => {
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
})
</script>

<style scoped>
.compare-slider {
  position: relative;
  max-width: 800px;
  margin: 0 auto;
  user-select: none;
}

.image-wrapper {
  position: relative;
  overflow: hidden;
  border-radius: 8px;
}

.base-image {
  width: 100%;
  height: auto;
  display: block;
}

.overlay-image {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

.overlay-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.slider-handle {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 40px;
  transform: translateX(-50%);
  cursor: ew-resize;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

.slider-line {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  background: #fff;
  box-shadow: 0 0 5px rgba(0, 0, 0, 0.5);
}

.slider-button {
  width: 40px;
  height: 40px;
  background: #409EFF;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
}

.label {
  position: absolute;
  top: 10px;
  background: rgba(0, 0, 0, 0.7);
  color: #fff;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
}

.label-before {
  left: 10px;
}

.label-after {
  right: 10px;
}
</style>
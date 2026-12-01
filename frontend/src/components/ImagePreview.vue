<template>
  <el-dialog
    v-model="visible"
    :show-close="false"
    class="image-preview-dialog"
    destroy-on-close
  >
    <div class="preview-container">
      <div class="preview-header">
        <span class="preview-title">{{ title }}</span>
        <div class="preview-actions">
          <el-button
            type="primary"
            class="download-btn"
            @click="downloadImage"
          >
            <el-icon><Download /></el-icon>
            {{ $t('common.download') || 'Download' }}
          </el-button>
          <el-button
            type="info"
            class="close-btn"
            @click="visible = false"
          >
            <el-icon><Close /></el-icon>
          </el-button>
        </div>
      </div>
      <div class="preview-body">
        <img :src="imageUrl" alt="preview" />
      </div>
    </div>
  </el-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import { Download, Close } from '@element-plus/icons-vue'

const props = defineProps({
  modelValue: Boolean,
  imageUrl: String,
  title: {
    type: String,
    default: 'Image Preview'
  }
})

const emit = defineEmits(['update:modelValue'])

const visible = ref(props.modelValue)

watch(() => props.modelValue, (val) => {
  visible.value = val
})

watch(visible, (val) => {
  emit('update:modelValue', val)
})

const downloadImage = () => {
  const link = document.createElement('a')
  link.href = props.imageUrl
  link.download = `image_${Date.now()}.png`
  link.click()
}
</script>

<style scoped>
:deep(.image-preview-dialog .el-dialog) {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  overflow: hidden;
}

:deep(.image-preview-dialog .el-dialog__header) {
  display: none;
}

:deep(.image-preview-dialog .el-dialog__body) {
  padding: 0;
}

.preview-container {
  display: flex;
  flex-direction: column;
  height: 80vh;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: #f8fafc;
  border-bottom: 1px solid #e2e8f0;
}

.preview-title {
  color: #1e293b;
  font-size: 16px;
  font-weight: 600;
}

.preview-actions {
  display: flex;
  gap: 12px;
}

.download-btn {
  background: #0ea5e9;
  border: none;
  border-radius: 8px;
  padding: 10px 20px;
  display: flex;
  align-items: center;
  gap: 8px;
  color: #fff;
}

.download-btn:hover {
  background: #0284c7;
}

.close-btn {
  background: #f1f5f9;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 10px;
  color: #64748b;
}

.close-btn:hover {
  background: #e2e8f0;
  color: #1e293b;
}

.preview-body {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  overflow: auto;
}

.preview-body img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  border-radius: 8px;
}
</style>

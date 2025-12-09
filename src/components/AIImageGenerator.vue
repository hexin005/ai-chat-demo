<template>
  <div class="ai-image-generator">
    <h2>AI图像生成器</h2>
    
    <div class="input-section">
      <textarea 
        v-model="prompt" 
        placeholder="请输入图像描述，越详细生成效果越好..."
        maxlength="500"
        :disabled="isGenerating"
      ></textarea>
      <div class="counter" :class="{ 'warning': prompt.length > 450 }">
        {{ prompt.length }}/500
      </div>
      
      <div class="options-section">
        <select v-model="size" :disabled="isGenerating">
          <option value="2K">2K (推荐)</option>
          <option value="1K">1K (更快)</option>
        </select>
        
        <div class="presets">
          <button 
            v-for="preset in promptPresets" 
            :key="preset.text"
            class="preset-btn"
            @click="applyPreset(preset.text)"
            :disabled="isGenerating"
            :title="preset.description"
          >
            {{ preset.label }}
          </button>
        </div>
      </div>
      
      <button 
        @click="handleGenerateImage" 
        :disabled="isGenerating || !prompt.trim()"
        class="generate-btn"
      >
        <span v-if="isGenerating" class="loading-spinner"></span>
        {{ isGenerating ? '生成中...' : '生成图像' }}
      </button>
    </div>
    
    <div v-if="error" class="error-message" @click="clearError">
      <span class="error-icon">⚠️</span>
      {{ error }}
      <span class="error-close">×</span>
    </div>
    
    <div v-if="imageUrl" class="result-section">
      <div class="result-header">
        <h3>生成结果</h3>
        <button class="regenerate-btn" @click="handleGenerateImage" :disabled="isGenerating">
          🔄 重新生成
        </button>
      </div>
      
      <div class="image-container">
        <img 
          :src="imageUrl" 
          alt="AI生成的图像" 
          @click="viewFullSize"
          loading="lazy"
        />
        <div class="image-overlay">
          <button class="overlay-btn" @click="viewFullSize" title="查看大图">
            🔍
          </button>
          <button class="overlay-btn" @click="downloadImage" title="下载">
            ⬇️
          </button>
        </div>
      </div>
      
      <div class="action-buttons">
        <button @click="copyImageUrl" :disabled="isGenerating">
          📋 复制图片链接
        </button>
        <button @click="downloadImage" :disabled="isGenerating">
          💾 下载图像
        </button>
      </div>
    </div>
    
    <!-- 全屏预览 -->
    <div v-if="fullSizeImage" class="full-size-overlay" @click="closeFullSize">
      <img 
        :src="fullSizeImage" 
        alt="全屏预览" 
        :class="{ 'loading': isLoadingFullImage }"
      />
      <button class="close-btn" @click.stop="closeFullSize">×</button>
      <button class="download-btn-full" @click.stop="downloadImage">
        💾 下载
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { generateImage } from '@/services/api'

const prompt = ref('')
const size = ref('2K')
const imageUrl = ref('')
const isGenerating = ref(false)
const error = ref('')
const fullSizeImage = ref('')
const isLoadingFullImage = ref(false)
const copySuccessMessage = ref('')

// 提示词预设
const promptPresets = [
  {
    label: '古风',
    text: '中国古代风格的山水画，云雾缭绕的山峰，清澈的溪流，远处有座古寺',
    description: '中国传统山水画风格'
  },
  {
    label: '现代',
    text: '现代城市夜景，高楼大厦，霓虹灯，车水马龙，玻璃幕墙反射的光影',
    description: '现代都市夜景'
  },
  {
    label: '抽象',
    text: '抽象艺术风格，色彩鲜艳，几何形状，流动的线条，梦幻氛围',
    description: '抽象艺术创作'
  },
  {
    label: '卡通',
    text: '可爱的卡通人物，明亮的色彩，圆润的形状，活泼的表情',
    description: '卡通风格创作'
  }
]

// 显示复制成功消息
const showCopySuccess = () => {
  copySuccessMessage.value = '复制成功！'
  setTimeout(() => {
    copySuccessMessage.value = ''
  }, 2000)
}

// 复制图片链接
const copyImageUrl = async () => {
  try {
    await navigator.clipboard.writeText(imageUrl.value)
    showCopySuccess()
  } catch (err) {
    // 备用方法
    const textArea = document.createElement('textarea')
    textArea.value = imageUrl.value
    document.body.appendChild(textArea)
    textArea.select()
    document.execCommand('copy')
    document.body.removeChild(textArea)
    showCopySuccess()
  }
}

// 应用预设提示词
const applyPreset = (presetText) => {
  prompt.value = presetText
}

// 清除错误消息
const clearError = () => {
  error.value = ''
}

// 生成图像
async function handleGenerateImage() {
  if (!prompt.value.trim()) {
    error.value = '请输入图像描述'
    return
  }
  
  isGenerating.value = true
  error.value = ''
  
  try {
    const result = await generateImage(prompt.value, size.value)
    
    if (result.success) {
      imageUrl.value = result.image_url
    } else {
      error.value = result.error || '生成图像失败'
    }
  } catch (err) {
    error.value = '请求出错，请检查网络连接'
    console.error(err)
  } finally {
    isGenerating.value = false
  }
}

// 查看全屏
function viewFullSize() {
  isLoadingFullImage.value = true
  fullSizeImage.value = imageUrl.value
  // 预加载图片
  const img = new Image()
  img.onload = () => {
    isLoadingFullImage.value = false
  }
  img.src = imageUrl.value
}

// 关闭全屏
function closeFullSize() {
  fullSizeImage.value = ''
  isLoadingFullImage.value = false
}

// 下载图像
function downloadImage() {
  if (!imageUrl.value) return
  
  // 创建一个临时链接下载图像
  const link = document.createElement('a')
  link.href = imageUrl.value
  link.download = `ai-generated-${Date.now()}.jpg`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// ESC键关闭全屏预览
const handleEscKey = (e) => {
  if (e.key === 'Escape' && fullSizeImage.value) {
    closeFullSize()
  }
}

// 组件挂载时添加键盘事件监听
onMounted(() => {
  document.addEventListener('keydown', handleEscKey)
})

// 组件卸载时移除键盘事件监听
onUnmounted(() => {
  document.removeEventListener('keydown', handleEscKey)
})
</script>

<style scoped>
.ai-image-generator {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
  font-family: 'Microsoft YaHei', sans-serif;
}

h2 {
  color: #333;
  margin-bottom: 20px;
  text-align: center;
  font-size: 1.5rem;
  font-weight: 600;
}

.input-section {
  margin-bottom: 20px;
}

textarea {
  width: 100%;
  height: 120px;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  resize: vertical;
  font-size: 16px;
  font-family: inherit;
  transition: border-color 0.3s;
}

textarea:focus {
  outline: none;
  border-color: #4CAF50;
  box-shadow: 0 0 0 2px rgba(76, 175, 80, 0.1);
}

textarea:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
}

.counter {
  text-align: right;
  font-size: 12px;
  color: #666;
  margin-top: 4px;
  transition: color 0.3s;
}

.counter.warning {
  color: #ff9800;
  font-weight: bold;
}

.options-section {
  display: flex;
  gap: 10px;
  margin: 10px 0;
  flex-wrap: wrap;
}

.options-section select {
  flex: 1;
  min-width: 150px;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 16px;
  background-color: white;
}

.presets {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.preset-btn {
  padding: 8px 12px;
  background-color: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
}

.preset-btn:hover:not(:disabled) {
  background-color: #e0e0e0;
  transform: translateY(-1px);
}

.preset-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.generate-btn {
  width: 100%;
  padding: 12px;
  background-color: #4CAF50;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.3s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.generate-btn:hover:not(:disabled) {
  background-color: #45a049;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

.generate-btn:active:not(:disabled) {
  transform: translateY(0);
}

.generate-btn:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

/* 加载动画 */
.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid transparent;
  border-top: 2px solid currentColor;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error-message {
  color: #d32f2f;
  padding: 12px;
  background-color: #ffebee;
  border-radius: 6px;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.error-message:hover {
  background-color: #ffcdd2;
}

.error-icon {
  font-size: 18px;
}

.error-close {
  margin-left: auto;
  font-weight: bold;
  font-size: 18px;
}

.result-section {
  margin-top: 30px;
  animation: fadeIn 0.5s ease;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.result-header h3 {
  margin: 0;
  color: #333;
  font-size: 1.2rem;
}

.regenerate-btn {
  padding: 6px 12px;
  background-color: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.regenerate-btn:hover:not(:disabled) {
  background-color: #e0e0e0;
}

.image-container {
  position: relative;
  display: inline-block;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s;
}

.image-container:hover {
  transform: scale(1.01);
  box-shadow: 0 6px 16px rgba(0,0,0,0.15);
}

.image-container img {
  max-width: 100%;
  max-height: 500px;
  border-radius: 8px;
  cursor: pointer;
  display: block;
}

.image-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  opacity: 0;
  transition: opacity 0.3s;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 15px;
}

.image-container:hover .image-overlay {
  opacity: 1;
}

.overlay-btn {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.9);
  color: #333;
  font-size: 18px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.overlay-btn:hover {
  background: white;
  transform: scale(1.1);
}

.action-buttons {
  margin-top: 15px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.action-buttons button {
  flex: 1;
  min-width: 150px;
  padding: 10px;
  background-color: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
}

.action-buttons button:hover:not(:disabled) {
  background-color: #e0e0e0;
  transform: translateY(-1px);
}

.action-buttons button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.full-size-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.9);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 2000;
  padding: 20px;
  animation: fadeIn 0.3s ease;
}

.full-size-overlay img {
  max-width: 100%;
  max-height: 90vh;
  animation: scaleIn 0.3s ease;
}

.full-size-overlay img.loading {
  opacity: 0.6;
}

.close-btn {
  position: absolute;
  top: 20px;
  right: 20px;
  width: 50px;
  height: 50px;
  background-color: rgba(255, 255, 255, 0.1);
  color: white;
  border: none;
  border-radius: 50%;
  font-size: 24px;
  cursor: pointer;
  transition: background-color 0.3s;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

.close-btn:hover {
  background-color: rgba(255, 255, 255, 0.2);
  transform: scale(1.1);
}

.download-btn-full {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  padding: 12px 24px;
  background-color: rgba(255, 255, 255, 0.9);
  color: #333;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
  z-index: 10;
}

.download-btn-full:hover {
  background-color: white;
  transform: translateX(-50%) scale(1.05);
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes scaleIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ai-image-generator {
    padding: 15px;
  }
  
  .options-section {
    flex-direction: column;
  }
  
  .presets {
    justify-content: center;
  }
  
  .action-buttons {
    flex-direction: column;
  }
  
  .result-header {
    flex-direction: column;
    gap: 10px;
    align-items: flex-start;
  }
  
  .full-size-overlay img {
    max-height: 80vh;
  }
  
  .close-btn, .download-btn-full {
    width: 40px;
    height: 40px;
    font-size: 18px;
  }
  
  .download-btn-full {
    font-size: 14px;
    padding: 10px 16px;
  }
}
</style>
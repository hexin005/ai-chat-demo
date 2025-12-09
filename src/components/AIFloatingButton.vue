<template>
  <div class="ai-floating-container">
    <!-- 遮罩层 - 弹窗显示时防止页面其他操作 -->
    <div 
      v-if="isDialogVisible" 
      class="dialog-overlay"
      @click="closeDialog"
      :class="{ 'overlay-visible': isDialogVisible }"
    ></div>
    
    <!-- 圆形AI按钮 -->
    <button 
      class="ai-floating-btn"
      ref="buttonRef"
      @mousedown="handleMouseDown"
      @touchstart="handleTouchStart"
      @click="handleClick"
      :class="{ 'active': isDialogVisible }"
      :style="buttonStyle"
      title="打开皮影AI助手"
    >
      <span class="ai-icon">🤖</span>
      <span class="pulse-effect"></span>
    </button>
    
    <!-- 对话框 -->
    <div 
      v-if="isDialogVisible" 
      class="ai-dialog"
      ref="dialogRef"
      :class="{ 'dialog-visible': isDialogVisible }"
    >
      <div class="dialog-header">
        <div class="header-left">
          <span class="dialog-icon">🧠</span>
          <h3>皮影AI助手</h3>
        </div>
        <button class="close-btn" @click="closeDialog" title="关闭">×</button>
      </div>
      
      <div class="dialog-content">
        <!-- 功能切换标签 -->
        <div class="tab-container">
          <button 
            class="tab-btn" 
            :class="{ active: activeTab === 'chat' }"
            @click="activeTab = 'chat'"
          >
            💬 对话
          </button>
          <button 
            class="tab-btn" 
            :class="{ active: activeTab === 'image' }"
            @click="activeTab = 'image'"
          >
            🖼️ 图像生成
          </button>
        </div>

        <!-- 对话功能区域 -->
        <div v-if="activeTab === 'chat'" class="chat-container" @wheel="preventScrollBubble">
          <!-- 对话历史 -->
          <div class="message-history" ref="messageHistory" @wheel="preventScrollBubble">
            <div v-if="messages.length === 0" class="empty-messages">
              <p>👋 你好！有什么可以帮你的？</p>
            </div>
            <div 
              v-for="(message, index) in messages" 
              :key="index" 
              :class="['message', message.role]"
            >
              <div class="message-avatar">{{ message.role === 'user' ? '👤' : '🤖' }}</div>
              <div 
                class="message-content"
                v-if="message.role === 'assistant'"
                v-html="marked(message.content)"
              ></div>
              <div 
class="message-content"
                v-else
              >{{ message.content }}</div>
          </div>
            <div v-if="isLoading" class="loading-message">
              <div class="message-avatar">🤖</div>
              <div class="message-content loading-dots">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>

          <!-- 输入区域 -->
          <div class="input-area">
            <input
              type="text"
              v-model="chatInput"
              @keyup.enter="sendChatMessage"
              placeholder="输入你的问题..."
              :disabled="isLoading"
              class="message-input"
              autocomplete="off"
              aria-label="对话输入"
            />
            <button 
              @click="sendChatMessage" 
              :disabled="isLoading || !chatInput.trim()"
              class="send-btn"
              title="发送消息"
              aria-label="发送消息"
            >
              <span class="send-icon">➤</span>
            </button>
          </div>
        </div>

        <!-- 图像生成功能区域 -->
        <div v-if="activeTab === 'image'" class="image-generator-container" @wheel="preventScrollBubble">
          <!-- 提示词输入 -->
          <div class="prompt-input-area">
            <textarea
              v-model="imagePrompt"
              placeholder="描述你想要生成的图像..."
              :disabled="isImageGenerating"
              rows="3"
              class="image-prompt-input"
              aria-label="图像生成提示词"
            ></textarea>
            
            <!-- 尺寸选择 -->
            <div class="size-selector">
              <label>图像尺寸：</label>
              <select v-model="imageSize" :disabled="isImageGenerating" class="size-select">
                <option value="1K">1K (1024×1024)</option>
                <option value="2K">2K (1792×1024)</option>
                <option value="4K">4K (2048×2048)</option>
              </select>
            </div>
            <button 
              @click="generateNewImage" 
              :disabled="isImageGenerating || !imagePrompt.trim()"
              class="generate-btn"
              aria-label="生成图像"
            >
              <span v-if="!isImageGenerating" class="generate-icon">✨</span>
              <span v-else class="loading-spinner"></span>
              {{ isImageGenerating ? '生成中...' : '生成图像' }}
            </button>
          </div>

          <!-- 图像结果 -->
          <div class="image-result" v-if="generatedImageUrl">
            <div class="image-container" :class="{ loading: isImageGenerating }">
              <img :src="generatedImageUrl" alt="生成的图像" v-if="generatedImageUrl" />
              <div v-if="isImageGenerating" class="image-loading">
                <div class="spinner"></div>
                <p>正在生成图像，请稍候...</p>
</div>
            </div>
            <div class="image-actions">
              <button @click="downloadImage" class="action-btn" title="下载图像">
                💾 下载
              </button>
              <button @click="copyImageLink" class="action-btn" title="复制链接">
                🔗 复制链接
              </button>
            </div>
</div>

          <!-- 错误提示 -->
          <div class="error-message" v-if="errorMessage">
            ❌ {{ errorMessage }}
          </div>
        </div>

        <!-- 预设提示词建议 -->
        <div class="preset-suggestions" v-if="activeTab === 'image'">
          <p class="suggestion-title">💡 推荐提示词：</p>
          <div class="preset-tags">
            <button 
              v-for="(preset, index) in imagePresets" 
              :key="index" 
              class="preset-tag"
              @click="usePreset(preset)"
              :disabled="isImageGenerating"
            >
              {{ preset }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { sendMessage, generateImage } from '../services/api'
import { marked } from 'marked'  // 导入marked库

// DOM引用
const buttonRef = ref(null)
const dialogRef = ref(null)
const messageHistory = ref(null)

// 状态管理
const isDialogVisible = ref(false)
const isDragging = ref(false)
const hasMoved = ref(false)
const lastClickTime = ref(0)

// 拖动数据
const dragData = reactive({
  startX: 0,
  startY: 0,
  translateX: 0,
  translateY: 0
})

// AI功能相关状态
const activeTab = ref('chat') // 'chat' 或 'image'
const chatInput = ref('')
const messages = ref([])
const isLoading = ref(false)
const imagePrompt = ref('')
const imageSize = ref('2K')
const generatedImageUrl = ref('')
const isImageGenerating = ref(false)
const errorMessage = ref('')

// 预设提示词
const imagePresets = [
  '可爱的卡通猫坐在窗台上',
  '未来科技感城市夜景',
  '宁静的乡村自然风光',
  '深海中的神秘生物',
  '太空站里的宇航员',
  '中国传统水墨画风格',
  '赛博朋克风格街道',
  '梦幻的星空下露营'
]

// 动画ID
let animationId = null

// 计算按钮样式
const buttonStyle = computed(() => ({
  transform: `translate(${dragData.translateX}px, ${dragData.translateY}px)`,
  '--current-x': `${dragData.translateX}px`,
  '--current-y': `${dragData.translateY}px`
}))

// 获取触摸或鼠标事件的坐标
const getEventCoords = (event) => {
  if (event.touches) {
    return { x: event.touches[0].clientX, y: event.touches[0].clientY }
  }
  return { x: event.clientX, y: event.clientY }
}

// 处理鼠标按下事件
const handleMouseDown = (event) => {
  startDrag(event)
  window.addEventListener('mousemove', handleMouseMove)
  window.addEventListener('mouseup', handleMouseUp)
}

// 处理触摸开始事件
const handleTouchStart = (event) => {
  startDrag(event)
  window.addEventListener('touchmove', handleTouchMove, { passive: false })
  window.addEventListener('touchend', handleTouchEnd)
}

// 开始拖动
const startDrag = (event) => {
  isDragging.value = true
  hasMoved.value = false
  const coords = getEventCoords(event)
  dragData.startX = coords.x - dragData.translateX
  dragData.startY = coords.y - dragData.translateY
}

// 处理鼠标移动事件
const handleMouseMove = (event) => {
  moveDrag(event)
}

// 处理触摸移动事件
const handleTouchMove = (event) => {
  event.preventDefault() // 防止页面滚动
  moveDrag(event)
}

// 防止滚动事件冒泡
const preventScrollBubble = (event) => {
  event.stopPropagation()
}

// 移动拖动
const moveDrag = (event) => {
  if (!isDragging.value) return
  hasMoved.value = true
  
  const coords = getEventCoords(event)
  const newX = coords.x - dragData.startX
  const newY = coords.y - dragData.startY
  
  // 限制在视窗内
  const rect = buttonRef.value.getBoundingClientRect()
  const maxX = window.innerWidth - rect.width
  const maxY = window.innerHeight - rect.height
  
  dragData.translateX = Math.max(0, Math.min(newX, maxX))
  dragData.translateY = Math.max(0, Math.min(newY, maxY))
}

// 处理鼠标松开事件
const handleMouseUp = () => {
  endDrag()
  window.removeEventListener('mousemove', handleMouseMove)
  window.removeEventListener('mouseup', handleMouseUp)
}

// 处理触摸结束事件
const handleTouchEnd = () => {
  endDrag()
  window.removeEventListener('touchmove', handleTouchMove)
  window.removeEventListener('touchend', handleTouchEnd)
}

// 结束拖动
const endDrag = () => {
  if (!isDragging.value) return
  isDragging.value = false
  
  // 边缘吸附效果
  const rect = buttonRef.value.getBoundingClientRect()
  const halfWidth = window.innerWidth / 2
  const halfHeight = window.innerHeight / 2
  
  // 吸附到最近的边缘
  if (rect.left < halfWidth && rect.right < halfWidth) {
    // 吸附到左侧
    dragData.translateX = 0
  } else if (rect.left > halfWidth && rect.right > halfWidth) {
    // 吸附到右侧
    dragData.translateX = window.innerWidth - rect.width
  }
  
  // Y轴吸附到顶部或底部（可选）
  // if (rect.top < halfHeight) {
  //   dragData.translateY = 0
  // } else {
  //   dragData.translateY = window.innerHeight - rect.height
  // }
}

// 处理点击事件
const handleClick = (event) => {
  // 防止拖动时触发点击
  if (hasMoved.value) {
    hasMoved.value = false
    return
  }
  
  // 双击检测
  const currentTime = Date.now()
  const isDoubleClick = currentTime - lastClickTime.value < 300
  lastClickTime.value = currentTime
  
  if (!isDoubleClick) {
    toggleDialog()
  }
}

// 切换对话框显示状态
const toggleDialog = () => {
  isDialogVisible.value = !isDialogVisible.value
  if (isDialogVisible.value) {
    // 显示对话框时禁止背景页面滚动
    document.body.style.overflow = 'hidden'
  } else {
    // 关闭对话框时恢复背景页面滚动
    document.body.style.overflow = 'auto'
  }

  if (isDialogVisible.value) {
    // 对话框显示时的操作
    nextTick(() => {
      // 确保对话框居中（即使样式已经设置，这里再确认一次）
      if (dialogRef.value) {
        const rect = dialogRef.value.getBoundingClientRect()
        const left = Math.max(0, (window.innerWidth - rect.width) / 2)
        const top = Math.max(0, (window.innerHeight - rect.height) / 2)
        dialogRef.value.style.left = `${left}px`
        dialogRef.value.style.top = `${top}px`
      }
      // 聚焦到输入框
      if (activeTab.value === 'chat') {
        const input = document.querySelector('.chat-container .input-area input')
        if (input) input.focus()
      }
    })
  }
}

// 关闭对话框
// 关闭对话框
const closeDialog = () => {
  isDialogVisible.value = false
  // 关闭对话框时恢复背景页面滚动
  document.body.style.overflow = 'auto'
}

// 优化 sendChatMessage 函数
async function sendChatMessage() {
  if (!chatInput.value.trim()) return;
const messageText = chatInput.value.trim();
  chatInput.value = '';
  
  // 添加用户消息到历史记录
  messages.value.push({
    role: 'user',
    content: messageText,
    timestamp: new Date()
  });
  
  isLoading.value = true;
  
  try {
    console.log('发送消息请求到后端:', { question: messageText, model: 'model1' });
    const response = await sendMessage(messageText, 'model1');
    console.log('收到API响应:', response);
    
    if (response && response.success) {
      messages.value.push({
        role: 'assistant',
        content: response.answer || response.content || '收到响应但内容为空',
        timestamp: new Date()
      });
    } else {
      const errorMsg = response?.error || '未知错误';
      const errorDetails = response?.details ? ` (${response.details})` : '';
      console.error('API调用失败:', errorMsg + errorDetails);
      messages.value.push({
        role: 'system',
        content: `错误: ${errorMsg}`,
timestamp: new Date()
      });
    }
  } catch (error) {
    console.error('聊天请求异常:', error);
    messages.value.push({
      role: 'system',
      content: `请求失败: ${error.message || '网络错误'}`,
      timestamp: new Date()
    });
  } finally {
    isLoading.value = false;
    nextTick(() => {
      scrollToBottom();
    });
  }
}

// 优化 generateNewImage 函数
async function generateNewImage() {
  if (!imagePrompt.value.trim()) return;
  
  isImageGenerating.value = true;
  generatedImageUrl.value = null;
  errorMessage.value = null;
  
  try {
    console.log('发送图像生成请求:', { 
      prompt: imagePrompt.value, 
      size: imageSize.value,
      model: 'model1' 
    });
    
    const response = await generateImage(
      imagePrompt.value, 
      imageSize.value, 
      'model1'
    );
    
    console.log('图像生成API响应:', response);
    
    if (response && response.success && response.image_url) {
      generatedImageUrl.value = response.image_url;
    } else {
      const errorMsg = response?.error || '生成图像失败: 响应格式错误';
      const errorDetails = response?.details ? ` (${response.details})` : '';
      errorMessage.value = errorMsg;
      console.error('图像生成失败:', errorMsg + errorDetails);
    }
  } catch (error) {
    console.error('图像生成请求异常:', error);
    errorMessage.value = `请求失败: ${error.message || '网络错误'}`;
  } finally {
    isImageGenerating.value = false;
  }
}

// 下载图像
const downloadImage = () => {
  if (!generatedImageUrl.value) return
  
  const link = document.createElement('a')
  link.href = generatedImageUrl.value
  link.download = `ai-generated-${Date.now()}.png`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 复制图像链接
const copyImageLink = async () => {
  if (!generatedImageUrl.value) return
  
  try {
    await navigator.clipboard.writeText(generatedImageUrl.value)
    // 简单的提示
    const originalText = errorMessage.value
    errorMessage.value = '链接已复制到剪贴板！'
    setTimeout(() => {
      if (errorMessage.value === '链接已复制到剪贴板！') {
        errorMessage.value = originalText
      }
    }, 2000)
  } catch (err) {
    errorMessage.value = '复制链接失败'
    console.error('复制失败:', err)
  }
}

// 使用预设提示词
const usePreset = (preset) => {
  imagePrompt.value = preset
}

// 滚动到底部
const scrollToBottom = () => {
  if (messageHistory.value) {
    messageHistory.value.scrollTop = messageHistory.value.scrollHeight
  }
}

// 键盘事件监听
const handleKeyDown = (event) => {
  // ESC键关闭对话框
  if (event.key === 'Escape' && isDialogVisible.value) {
    closeDialog()
  }
}

// 组件挂载
onMounted(() => {
  // 添加键盘事件监听
  window.addEventListener('keydown', handleKeyDown)
  
  // 初始化位置 - 右下角
  const rect = buttonRef.value.getBoundingClientRect()
  dragData.translateX = window.innerWidth - rect.width - 20
dragData.translateY = window.innerHeight - rect.height - 20
})

// 组件卸载
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
})
</script>

<style scoped>
.ai-floating-container {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
pointer-events: none;
  z-index: 9999;
}

/* 遮罩层样式 */
.dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
  z-index: 9998;
}

.dialog-overlay.overlay-visible {
  opacity: 1;
  pointer-events: auto;
}

/* 悬浮按钮样式 */
.ai-floating-btn {
  position: fixed;
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 50%;
  color: white;
  font-size: 24px;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  transition: all 0.3s ease;
  pointer-events: auto;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  user-select: none;
  touch-action: none;
  overflow: hidden;
}

.ai-floating-btn::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  transition: width 0.6s, height 0.6s;
  transform: translate(-50%, -50%);
}

.ai-floating-btn:hover::before {
  width: 200px;
  height: 200px;
}

.ai-floating-btn:hover {
  transform: scale(1.1) translate(var(--current-x), var(--current-y));
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.ai-floating-btn.active {
  background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
  transform: scale(0.95) translate(var(--current-x), var(--current-y));
}

.ai-icon {
  z-index: 1;
  transition: transform 0.3s ease;
}

.ai-floating-btn:hover .ai-icon {
  transform: scale(1.2);
}

/* 脉冲效果 */
.pulse-effect {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: rgba(102, 126, 234, 0.5);
  transform: translate(-50%, -50%);
  animation: pulse 2s infinite;
  pointer-events: none;
}

@keyframes pulse {
  0% {
    transform: translate(-50%, -50%) scale(1);
    opacity: 0.8;
  }
  70% {
    transform: translate(-50%, -50%) scale(1.5);
    opacity: 0;
  }
  100% {
    transform: translate(-50%, -50%) scale(1);
    opacity: 0;
  }
}

/* 对话框样式 - 修改为始终居中显示 */
.ai-dialog {
  position: fixed;
  width: 95%;
  max-width: 800px;
  height: 90vh;
  max-height: 90vh;
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
  opacity: 0;
  transform: scale(0.9) translateY(20px);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  pointer-events: none;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  /* 确保对话框在屏幕正中央 */
  left: 50% !important;
  top: 50% !important;
  transform-origin: center;
  margin-left: -400px; /* 半宽的负值，当max-width为800px时 */
  margin-top: -45vh; /* 半高的负值，当max-height为90vh时 */
  /* 实现滚动隔离，防止滚动传递到页面 */
  overscroll-behavior: contain;
}

.ai-dialog.dialog-visible {
  opacity: 1;
  transform: scale(1) translateY(0);
  pointer-events: auto;
  animation: dialogAppear 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

/* 响应式调整，确保在不同屏幕尺寸下也能正确居中 */
@media (max-width: 1024px) {
  .ai-dialog {
    width: 95%;
    max-width: 700px;
    height: 85vh;
    margin-left: -350px; /* 半宽的负值 */
    margin-top: -42.5vh; /* 半高的负值 */
  }
}

@media (max-width: 768px) {
  .ai-dialog {
    width: 98%;
    height: 95vh;
    max-width: none;
    max-height: 95vh;
    margin-left: -49%; /* 半宽的负值 */
    margin-top: -47.5vh; /* 半高的负值 */
  }
}

@media (max-width: 480px) {
  .ai-dialog {
    width: 100%;
    height: 100%;
    max-width: none;
    max-height: none;
    border-radius: 0;
    margin-left: -50%; /* 半宽的负值 */
    margin-top: -50vh; /* 半高的负值 */
  }
}

/* 对话框头部 */
.dialog-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  background: linear-gradient(to right, #667eea, #764ba2);
  color: white;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.dialog-icon {
  font-size: 24px;
}

.dialog-header h3 {
margin: 0;
  font-size: 18px;
  font-weight: 600;
}
.close-btn {
  background: none;
  border: none;
  color: white;
  font-size: 28px;
  cursor: pointer;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background-color 0.3s;
}

.close-btn:hover {
  background-color: rgba(255, 255, 255, 0.2);
}
/* 对话框内容 */
.dialog-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  /* 实现滚动隔离 */
  overscroll-behavior: contain;
  /* 隐藏滚动条但保留滚动功能 */
  scrollbar-width: thin;
  scrollbar-color: #ccc transparent;
}

.dialog-content::-webkit-scrollbar {
  width: 6px;
}

.dialog-content::-webkit-scrollbar-track {
  background: transparent;
}

.dialog-content::-webkit-scrollbar-thumb {
  background-color: #ccc;
  border-radius: 3px;
}

/* 标签切换样式 */
.tab-container {
  display: flex;
  border-bottom: 1px solid #e0e0e0;
  margin-bottom: 16px;
}

.tab-btn {
  flex: 1;
  padding: 12px;
  border: none;
  background: none;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  color: #666;
  transition: all 0.3s ease;
  position: relative;
}

.tab-btn:hover {
  background-color: #f5f5f5;
}

.tab-btn.active {
  color: #1890ff;
  font-weight: 600;
}

.tab-btn.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 2px;
  background-color: #1890ff;
}

/* 对话区域样式 */
.chat-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.message-history {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
  border-radius: 12px;
  margin-bottom: 16px;
  /* 实现滚动隔离 */
  overscroll-behavior: contain;
  box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.05);
}

/* 输入区域样式优化 */
.input-area {
  display: flex;
  gap: 12px;
  padding: 16px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.input-area:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
}

.message-input {
  flex: 1;
  padding: 12px 16px;
  border: 2px solid #e8e8e8;
  border-radius: 24px;
  font-size: 14px;
  transition: all 0.3s ease;
  outline: none;
  background: #fafafa;
}

.message-input:focus {
  border-color: #667eea;
  background: white;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
  transform: translateY(-1px);
}

.message-input::placeholder {
  color: #aaa;
}

.message-input:disabled {
  background: #f0f0f0;
  cursor: not-allowed;
  opacity: 0.6;
}

.send-btn {
  width: 44px;
  height: 44px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 50%;
  color: white;
  font-size: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  outline: none;
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.1);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
  animation: pulse 0.6s ease-in-out;
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: #ccc;
}

.send-icon {
  transition: transform 0.3s ease;
}

.send-btn:hover:not(:disabled) .send-icon {
  transform: translateX(3px);
}

/* 图像生成区域样式优化 */
.prompt-input-area {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 16px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  margin-bottom: 16px;
}

.prompt-input-area:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
}

.image-prompt-input {
  padding: 12px 16px;
  border: 2px solid #e8e8e8;
  border-radius: 12px;
  font-size: 14px;
  transition: all 0.3s ease;
  outline: none;
  background: #fafafa;
  resize: vertical;
  min-height: 80px;
}

.image-prompt-input:focus {
  border-color: #667eea;
  background: white;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
  transform: translateY(-1px);
}

.image-prompt-input::placeholder {
  color: #aaa;
}

.image-prompt-input:disabled {
  background: #f0f0f0;
  cursor: not-allowed;
  opacity: 0.6;
}

.size-selector {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.size-selector label {
  font-size: 14px;
  color: #666;
  font-weight: 500;
}

.size-select {
  padding: 8px 12px;
  border: 2px solid #e8e8e8;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.3s ease;
  outline: none;
  background: white;
  cursor: pointer;
}

.size-select:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
}

.size-select:disabled {
  background: #f0f0f0;
  cursor: not-allowed;
  opacity: 0.6;
}

.generate-btn {
  padding: 12px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 24px;
  color: white;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  outline: none;
  margin-left: auto;
}

.generate-btn:hover:not(:disabled) {
box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

.generate-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: #ccc;
}

.generate-icon {
  font-size: 16px;
}

.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* 图像结果样式优化 */
.image-result {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 24px;
  background: white;
  border-radius: 12px;
  margin-bottom: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.image-result:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
}

.image-container {
  position: relative;
  max-width: 100%;
  max-height: 100%;
  width: 100%;
  height: 50vh;
  overflow: hidden;
  border-radius: 12px;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.image-container img {
  max-width: 100%;
  max-height: 100%;
  width: auto;
  height: auto;
  object-fit: contain;
  transition: all 0.3s ease;
  border-radius: 8px;
}

.image-container.loading img {
  opacity: 0.3;
}

.image-loading {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 12px;
  gap: 16px;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 3px solid #e8e8e8;
  border-top: 3px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.image-actions {
  display: flex;
  gap: 12px;
  margin-top: 20px;
}

.action-btn {
  padding: 10px 20px;
  background: white;
  border: 2px solid #667eea;
  color: #667eea;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 8px;
}

.action-btn:hover {
  background: #667eea;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

/* 预设提示词样式优化 */
.preset-suggestions {
  margin-top: auto;
  padding: 16px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 -2px 12px rgba(0, 0, 0, 0.08);
}

.suggestion-title {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
  font-weight: 500;
}

.preset-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.preset-tag {
  padding: 8px 14px;
  background-color: #f5f5f5;
  border: 1px solid #e0e0e0;
  border-radius: 20px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #666;
}

.preset-tag:hover:not(:disabled) {
  background-color: #667eea;
  color: white;
  border-color: #667eea;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.preset-tag:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 消息样式优化 */
.message {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  margin-bottom: 16px;
  animation: fadeIn 0.3s ease-out;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  flex-shrink: 0;
}

.message.user .message-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 18px;
  font-size: 14px;
  line-height: 1.5;
  word-wrap: break-word;
  position: relative;
}

.message.user .message-content {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-bottom-right-radius: 4px;
}

.message.assistant .message-content {
  background: white;
  color: #333;
  border-bottom-left-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

/* 加载消息样式 */
.loading-message {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 16px;
}

.loading-dots {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
  background: white;
  border-radius: 18px;
  border-bottom-left-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.loading-dots span {
  width: 8px;
  height: 8px;
  background: #667eea;
  border-radius: 50%;
  animation: loading 1.4s infinite ease-in-out both;
}

.loading-dots span:nth-child(1) {
  animation-delay: -0.32s;
}

.loading-dots span:nth-child(2) {
  animation-delay: -0.16s;
}

/* 空消息提示 */
.empty-messages {
  text-align: center;
  color: #999;
  font-size: 16px;
  padding: 40px 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.empty-messages p {
  margin: 0;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes loading {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ai-dialog {
    width: 95%;
    height: 80vh;
    max-height: 70vh;
    border-radius: 12px;
  }
  
  .dialog-content {
    padding: 16px;
  }
  
  .message-content {
    max-width: 85%;
  }
  
  .image-container {
    max-height: 250px;
  }
  
  .image-container img {
    max-height: 250px;
  }
  
  .ai-floating-btn {
    width: 56px;
    height: 56px;
    font-size: 20px;
  }
}

@media (max-width: 480px) {
  .ai-dialog {
    width: 100%;
    height: 100%;
    max-width: none;
    max-height: none;
    border-radius: 0;
  }
  
  .dialog-header {
    padding: 16px;
  }
  
  .dialog-content {
    padding: 12px;
  }
}

/* Markdown样式 */
.message-content h1, .message-content h2, .message-content h3 {
  color: #333;
  margin: 16px 0 8px 0;
  font-weight: 600;
}

.message-content h1 {
  font-size: 20px;
  border-bottom: 1px solid #eee;
  padding-bottom: 4px;
}

.message-content h2 {
  font-size: 18px;
}

.message-content h3 {
  font-size: 16px;
}

.message-content p {
  margin: 8px 0;
  line-height: 1.6;
}

.message-content strong {
  font-weight: 600;
  color: #1a1a1a;
}

.message-content em {
  font-style: italic;
}

.message-content ul, .message-content ol {
  margin: 8px 0 8px 20px;
}

.message-content li {
  margin: 4px 0;
  line-height: 1.5;
}

.message-content code {
  background-color: #f0f0f0;
  padding: 2px 4px;
  border-radius: 4px;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 0.9em;
}

.message-content pre {
  background-color: #f5f5f5;
  padding: 12px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 8px 0;
  border: 1px solid #eee;
}

.message-content pre code {
  background-color: transparent;
  padding: 0;
}

.message-content a {
  color: #667eea;
  text-decoration: none;
}

.message-content a:hover {
  text-decoration: underline;
}

.message-content blockquote {
  border-left: 3px solid #667eea;
  margin: 8px 0;
  padding: 4px 12px;
  color: #666;
  font-style: italic;
}

.message-content hr {
  border: none;
  border-top: 1px solid #eee;
  margin: 16px 0;
}

.ai-dialog {
  /* 其他样式保持不变 */
  /* 实现滚动隔离，防止滚动传递到页面 */
  overscroll-behavior: contain;
}
</style>
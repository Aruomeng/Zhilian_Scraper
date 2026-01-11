<template>
  <div class="app-container" :class="{ 'dark-mode': isDarkMode }">
    <!-- 头部标题栏 -->
    <div class="app-header">
      <h1 class="title">
        <el-icon class="title-icon"><Histogram /></el-icon>
        智联招聘职位爬虫
        <span class="subtitle">现代化 · 高效 · 智能</span>
      </h1>
      <el-button 
        class="theme-toggle" 
        :icon="isDarkMode ? Sunny : Moon" 
        circle 
        @click="toggleDarkMode"
        size="default"
      />
    </div>

    <!-- 主体内容：左右布局 -->
    <div class="main-content">
      <!-- 左侧：配置区 -->
      <div class="left-panel">
        <el-card class="config-card" shadow="never">
          <template #header>
            <div class="card-header">
              <el-icon><Setting /></el-icon>
              <span>爬取配置</span>
            </div>
          </template>

          <el-form :model="form" label-width="100px" size="default">
            <!-- 关键词 -->
            <el-form-item label="关键词">
              <el-input v-model="form.keyword" placeholder="请输入职位关键词" clearable>
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
              </el-input>
              <div style="margin-top: 8px; display: flex; gap: 8px; align-items: center;">
                <el-upload
                  accept=".txt"
                  :show-file-list="false"
                  :auto-upload="false"
                  :on-change="handleFileUpload"
                >
                  <el-button size="small" :icon="Upload">批量上传关键词</el-button>
                </el-upload>
                <span v-if="keywordList.length > 0" style="color: #67C23A; font-size: 12px;">
                  已加载 {{ keywordList.length }} 个关键词
                </span>
                <el-button v-if="keywordList.length > 0" size="small" text @click="clearKeywordList">
                  清空
                </el-button>
              </div>
              <div v-if="keywordList.length > 0" style="margin-top: 8px;">
                <el-tag 
                  v-for="(kw, idx) in keywordList.slice(0, 5)" 
                  :key="idx" 
                  size="small" 
                  style="margin-right: 6px; margin-bottom: 4px;"
                >
                  {{ kw }}
                </el-tag>
                <el-tag v-if="keywordList.length > 5" size="small">
                  ...共{{ keywordList.length }}个
                </el-tag>
              </div>
              <div style="font-size: 11px; color: #909399; margin-top: 4px;">
                提示：上传TXT文件，每行一个关键词，将按顺序依次爬取
              </div>
            </el-form-item>

            <!-- 城市选择 -->
            <el-form-item label="选择城市">
              <div class="city-grid">
                <el-checkbox-button 
                  v-for="city in cities" 
                  :key="city.code" 
                  v-model="form.selectedCities"
                  :label="city"
                  size="small"
                >
                  {{ city.name }}
                </el-checkbox-button>
              </div>
            </el-form-item>

            <!-- 页数 -->
            <el-form-item label="爬取页数">
              <el-input-number v-model="form.pages" :min="1" :max="100" size="default" />
              <span class="form-hint">每页约20条</span>
            </el-form-item>

            <!-- 保存路径 -->
            <el-form-item label="保存路径">
              <el-input v-model="form.savePath" placeholder="保存路径" size="default">
                <template #prefix>
                  <el-icon><FolderOpened /></el-icon>
                </template>
              </el-input>
              <div style="margin-top: 8px;">
                <el-button size="small" @click="handleBrowseSaveFolder" :icon="FolderAdd">浏览</el-button>
                <el-button size="small" @click="handleOpenSaveFolder" :icon="View">预览</el-button>
              </div>
            </el-form-item>

            <!-- 保存格式 -->
            <el-form-item label="保存格式">
              <el-checkbox-group v-model="form.formats">
                <el-checkbox label="csv">CSV</el-checkbox>
                <el-checkbox label="json">JSON</el-checkbox>
                <el-checkbox label="excel">Excel</el-checkbox>
              </el-checkbox-group>
            </el-form-item>

            <!-- 操作按钮 -->
            <el-form-item label=" ">
              <div style="display: flex; justify-content: center; margin-top: 20px; gap: 12px; width: 100%;">
                <el-button 
                  type="primary" 
                  :loading="isRunning" 
                  @click="handleStartScraping" 
                  :icon="VideoPlay" 
                  size="large" 
                  style="flex: 0 0 45%;"
                >
                  开始爬取
                </el-button>
                <el-button 
                  type="danger" 
                  :disabled="!isRunning" 
                  @click="stopScraping" 
                  :icon="VideoPause" 
                  size="large" 
                  style="flex: 0 0 45%;"
                >
                  停止
                </el-button>
              </div>
            </el-form-item>
          </el-form>
        </el-card>
      </div>

      <!-- 右侧：进度和日志区 -->
      <div class="right-panel">
        <!-- 进度区 -->
        <el-card class="progress-card" shadow="never">
          <template #header>
            <div class="card-header">
              <el-icon><DataAnalysis /></el-icon>
              <span>爬取进度</span>
            </div>
          </template>

          <div class="progress-content">
            <div class="status-row">
              <span class="label">状态：</span>
              <el-tag :type="statusType" size="large">{{ currentStatus }}</el-tag>
            </div>

            <el-progress :percentage="progress" :status="progressStatus" :stroke-width="20" />

            <div class="stats-row">
              已完成: {{ citiesDone }}/{{ citiesTotal }} 城市 | 获取职位: {{ jobsCount }} 条
            </div>
          </div>
        </el-card>

        <!-- 日志区 -->
        <el-card class="log-card" shadow="never">
          <template #header>
            <div class="card-header">
              <el-icon><Document /></el-icon>
              <span>运行日志</span>
              <el-button text @click="clearLogs" class="clear-btn" size="small">清空</el-button>
            </div>
          </template>

          <div class="log-content" ref="logContainer">
            <div v-for="(log, index) in logs" :key="index" :class="['log-item', `log-${log.level.toLowerCase()}`]">
              <span class="log-time">[{{ log.timestamp }}]</span>
              <span class="log-message">{{ log.message }}</span>
            </div>
            <div v-if="logs.length === 0" class="log-empty">
              暂无日志信息
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 文件夹浏览对话框 -->
    <el-dialog v-model="showBrowserDialog" title="选择保存目录" width="600px">
      <div class="folder-browser">
        <!-- 快捷路径 -->
        <div class="quick-paths">
          <el-button size="small" @click="navigateToPath(commonPaths.home)">
            <el-icon><HomeFilled /></el-icon>主目录
          </el-button>
          <el-button size="small" @click="navigateToPath(commonPaths.desktop)">
            <el-icon><Monitor /></el-icon>桌面
          </el-button>
          <el-button size="small" @click="navigateToPath(commonPaths.documents)">
            <el-icon><Document /></el-icon>文档
          </el-button>
          <el-button size="small" @click="navigateToPath(commonPaths.data)">
            <el-icon><Folder /></el-icon>DATA
          </el-button>
        </div>

        <!-- 当前路径 -->
        <div class="current-path">
          <el-input v-model="browserCurrentPath" readonly>
            <template #prepend>当前路径</template>
            <template #append>
              <el-button @click="navigateToParent" :disabled="!browserParentPath">
                <el-icon><Top /></el-icon>上级
              </el-button>
            </template>
          </el-input>
        </div>

        <!-- 目录列表 -->
        <div class="directory-list">
          <el-scrollbar height="300px">
            <div 
              v-for="dir in directories" 
              :key="dir.path"
              class="directory-item"
              @click="navigateToPath(dir.path)"
            >
              <el-icon><Folder /></el-icon>
              <span>{{ dir.name }}</span>
            </div>
            <div v-if="directories.length === 0" class="empty-hint">
              此目录下没有子文件夹
            </div>
          </el-scrollbar>
        </div>
      </div>

      <template #footer>
        <el-button @click="showBrowserDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSelectCurrentPath">
          选择此目录
        </el-button>
      </template>
    </el-dialog>

    <!-- 验证码对话框 -->
    <el-dialog 
      v-model="captchaRequired" 
      title="🔒 需要人工验证" 
      width="600px"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
    >
      <el-alert
        title="检测到验证码"
        type="warning"
        :closable="false"
        show-icon
        style="margin-bottom: 20px;"
      >
        <template #default>
          <p>智联招聘要求验证您的身份。请按照以下步骤完成验证：</p>
          <ol style="margin: 10px 0; padding-left: 20px;">
            <li>点击下方"在浏览器中打开验证页面"按钮</li>
            <li>在打开的浏览器页面中完成人机验证</li>
            <li>验证成功后回到此页面点击"我已完成验证"</li>
          </ol>
        </template>
      </el-alert>
      
      <div>
        <p style="margin-bottom: 8px;"><strong>验证URL:</strong></p>
        <el-input v-model="captchaUrl" readonly>
          <template #prefix>
            <el-icon><View /></el-icon>
          </template>
        </el-input>
      </div>
      
      <template #footer>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <el-text type="info" size="small">
            💡 验证后Cookie会自动保存，下次无需重复验证
          </el-text>
          <div style="display: flex; gap: 12px;">
            <el-button @click="openVerificationPage" type="primary" :icon="View">
              在浏览器中打开验证页面
            </el-button>
            <el-button @click="confirmVerification" type="success">
              我已完成验证
            </el-button>
          </div>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Histogram, Setting, Search, FolderOpened, DataAnalysis, Document, VideoPlay, VideoPause, View, FolderAdd, Folder, HomeFilled, Monitor, Top, Upload, Moon, Sunny } from '@element-plus/icons-vue'
import axios from 'axios'

// 导入composables
import { useTheme } from './composables/useTheme'
import { useFileUpload } from './composables/useFileUpload'
import { useFolderBrowser } from './composables/useFolderBrowser'
import { useScraper } from './composables/useScraper'

// 导入样式
import './styles/app.css'

// 使用主题composable
const { isDarkMode, toggleDarkMode } = useTheme()

// 使用文件上传composable
const { keywordList, handleFileUpload, clearKeywordList } = useFileUpload()

// 使用文件夹浏览composable
const {
  showBrowserDialog,
  browserCurrentPath,
  browserParentPath,
  directories,
  commonPaths,
  navigateToPath,
  navigateToParent,
  selectCurrentPath,
  browseSaveFolder,
  openSaveFolder
} = useFolderBrowser()

// 使用爬虫composable
const {
  isRunning,
  currentStatus,
  statusType,
  progressStatus,
  progress,
  citiesDone,
  citiesTotal,
  jobsCount,
  logs,
  logContainer,
  captchaRequired,
  captchaUrl,
  startScraping,
  stopScraping,
  clearLogs,
  openVerificationPage,
  confirmVerification,
  setupWebSocket
} = useScraper()

// 城市列表
const cities = ref([])

// 表单数据
const form = reactive({
  keyword: '',
  selectedCities: [],
  pages: 20,
  savePath: '/Users/tianyuhang/文稿',
  formats: ['csv']
})

// 加载城市列表
const loadCities = async () => {
  try {
    const response = await axios.get('/api/cities')
    cities.value = response.data.cities
    // 默认选中北京和上海
    form.selectedCities = cities.value.filter(c => ['北京', '上海'].includes(c.name))
  } catch (error) {
    ElMessage.error('加载城市列表失败')
  }
}

// 包装函数以传递参数
const handleSelectCurrentPath = () => selectCurrentPath(form)
const handleBrowseSaveFolder = () => browseSaveFolder(form)
const handleOpenSaveFolder = () => openSaveFolder(form.savePath)
const handleStartScraping = () => startScraping(form, keywordList.value)

// 设置WebSocket并加载城市
setupWebSocket()
onMounted(() => {
  loadCities()
})
</script>

<style scoped>
/* 样式已移至 styles/app.css */
</style>

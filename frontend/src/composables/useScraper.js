/**
 * 爬虫 Composable
 * 管理爬虫任务、WebSocket连接和状态
 */
import { ref, nextTick, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElNotification } from 'element-plus'
import { io } from 'socket.io-client'
import axios from 'axios'

export function useScraper() {
    // 状态
    const isRunning = ref(false)
    const currentTaskId = ref(null)
    const currentStatus = ref('就绪')
    const statusType = ref('success')
    const progressStatus = ref('')
    const progress = ref(0)
    const citiesDone = ref(0)
    const citiesTotal = ref(0)
    const jobsCount = ref(0)
    const logs = ref([])
    const logContainer = ref(null)

    // 验证码相关
    const captchaRequired = ref(false)
    const captchaUrl = ref('')
    const captchaTaskId = ref(null)

    // WebSocket连接
    let socket = null

    // 连接WebSocket
    const connectWebSocket = () => {
        socket = io('http://localhost:5001', {
            transports: ['websocket']
        })

        socket.on('connect', () => {
            console.log('WebSocket已连接')
        })

        socket.on('log', (data) => {
            logs.value.push(data)
            nextTick(() => {
                if (logContainer.value) {
                    logContainer.value.scrollTop = logContainer.value.scrollHeight
                }
            })
        })

        socket.on('progress', (data) => {
            progress.value = Math.round(data.percentage)
        })

        socket.on('stats', (data) => {
            citiesDone.value = data.cities_done
            citiesTotal.value = data.cities_total
            jobsCount.value = data.jobs_count
        })

        socket.on('status', (data) => {
            currentStatus.value = data.status
            const colorMap = {
                'primary': 'primary',
                'success': 'success',
                'warning': 'warning',
                'danger': 'danger'
            }
            statusType.value = colorMap[data.color] || 'info'

            if (data.color === 'success') {
                progressStatus.value = 'success'
            }
        })

        socket.on('complete', (data) => {
            const cities_done = data.cities_done || 0
            const cities_total = data.cities_total || 0
            const total_jobs = data.total_jobs || 0

            ElNotification({
                title: '爬取完成',
                message: `成功: ${cities_done}/${cities_total} 城市，共获取 ${total_jobs} 条职位`,
                type: 'success',
                duration: 5000
            })
            isRunning.value = false
            progressStatus.value = 'success'
        })

        // 验证码事件
        socket.on('captcha_required', (data) => {
            captchaRequired.value = true
            captchaUrl.value = data.url
            captchaTaskId.value = data.task_id

            ElNotification({
                title: '需要人工验证',
                message: data.message,
                type: 'warning',
                duration: 0  // 不自动关闭
            })
        })
    }

    // 开始爬取
    const startScraping = async (form, keywordList) => {
        // 判断是批量爬取还是单个爬取
        const keywords = keywordList.length > 0 ? keywordList : [form.keyword.trim()]

        // 验证
        if (keywords.length === 0 || (keywords.length === 1 && !keywords[0])) {
            ElMessage.warning('请输入搜索关键词或上传关键词文件')
            return
        }
        if (form.selectedCities.length === 0) {
            ElMessage.warning('请至少选择一个城市')
            return
        }
        if (form.formats.length === 0) {
            ElMessage.warning('请至少选择一种保存格式')
            return
        }

        // 批量任务提示
        if (keywords.length > 1) {
            ElNotification({
                title: '批量任务',
                message: `将依次爬取 ${keywords.length} 个关键词`,
                type: 'info',
                duration: 3000
            })
        }

        try {
            const response = await axios.post('/api/scrape/start', {
                keywords: keywords,  // 发送关键词数组
                cities: form.selectedCities,
                pages: form.pages,
                save_path: form.savePath,
                formats: form.formats
            })

            currentTaskId.value = response.data.task_id
            isRunning.value = true
            progress.value = 0
            citiesDone.value = 0
            citiesTotal.value = form.selectedCities.length * keywords.length  // 总任务数
            jobsCount.value = 0
            progressStatus.value = ''

            ElMessage.success(keywords.length > 1
                ? `批量任务已启动，共${keywords.length}个关键词`
                : '爬取任务已启动')
        } catch (error) {
            ElMessage.error(error.response?.data?.error || '启动失败')
        }
    }

    // 停止爬取
    const stopScraping = async () => {
        if (!currentTaskId.value) return

        try {
            await axios.post(`/api/scrape/stop/${currentTaskId.value}`)
            ElMessage.info('已请求停止爬取')
        } catch (error) {
            ElMessage.error('停止失败')
        }
    }

    // 清空日志
    const clearLogs = () => {
        logs.value = []
        ElMessage.success('日志已清空')
    }

    // 打开验证页面
    const openVerificationPage = async () => {
        try {
            await axios.post('/api/open-verification-url', {
                url: captchaUrl.value
            })
            ElMessage.success('验证页面已在浏览器中打开')
        } catch (error) {
            ElMessage.error('无法打开验证页面')
        }
    }

    // 确认验证完成
    const confirmVerification = async () => {
        try {
            await axios.post(`/api/verification-complete/${captchaTaskId.value}`)

            captchaRequired.value = false
            ElMessage.success('验证已确认，爬虫继续运行')
        } catch (error) {
            ElMessage.error('验证确认失败')
        }
    }

    // 生命周期 - 挂载时连接WebSocket
    const setupWebSocket = () => {
        onMounted(() => {
            connectWebSocket()
        })

        onUnmounted(() => {
            if (socket) {
                socket.disconnect()
            }
        })
    }

    return {
        // 状态
        isRunning,
        currentTaskId,
        currentStatus,
        statusType,
        progressStatus,
        progress,
        citiesDone,
        citiesTotal,
        jobsCount,
        logs,
        logContainer,
        // 验证码
        captchaRequired,
        captchaUrl,
        // 方法
        connectWebSocket,
        startScraping,
        stopScraping,
        clearLogs,
        openVerificationPage,
        confirmVerification,
        setupWebSocket
    }
}

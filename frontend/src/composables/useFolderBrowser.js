/**
 * 文件夹浏览 Composable
 * 管理文件夹浏览对话框和路径导航
 */
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

export function useFolderBrowser() {
    // 对话框状态
    const showBrowserDialog = ref(false)
    const browserCurrentPath = ref('')
    const browserParentPath = ref(null)
    const directories = ref([])

    // 常用路径
    const commonPaths = reactive({
        home: '',
        desktop: '',
        documents: '',
        downloads: '',
        data: ''
    })

    // 加载常用路径
    const loadCommonPaths = async () => {
        try {
            const response = await axios.get('/api/common-paths')
            Object.assign(commonPaths, response.data)
        } catch (error) {
            console.error('加载常用路径失败', error)
        }
    }

    // 导航到指定路径
    const navigateToPath = async (path) => {
        try {
            const response = await axios.post('/api/list-directories', { path })
            browserCurrentPath.value = response.data.current_path
            browserParentPath.value = response.data.parent_path
            directories.value = response.data.directories
        } catch (error) {
            ElMessage.error('无法访问此目录')
        }
    }

    // 导航到上级目录
    const navigateToParent = () => {
        if (browserParentPath.value) {
            navigateToPath(browserParentPath.value)
        }
    }

    // 选择当前路径
    const selectCurrentPath = (form) => {
        form.savePath = browserCurrentPath.value
        showBrowserDialog.value = false
        ElMessage.success('目录已选择')
    }

    // 浏览并选择保存文件夹
    const browseSaveFolder = async (form) => {
        showBrowserDialog.value = true
        await loadCommonPaths()
        navigateToPath(form.savePath || commonPaths.data || commonPaths.home)
    }

    // 打开保存文件夹（预览）
    const openSaveFolder = (savePath) => {
        const path = savePath.trim()
        if (!path) {
            ElMessage.warning('请先输入保存路径')
            return
        }

        axios.post('/api/open-folder', { path })
            .then(() => {
                ElMessage.success('文件夹已打开')
            })
            .catch((error) => {
                ElMessage.error(error.response?.data?.error || '无法打开文件夹，请检查路径是否正确')
            })
    }

    return {
        showBrowserDialog,
        browserCurrentPath,
        browserParentPath,
        directories,
        commonPaths,
        loadCommonPaths,
        navigateToPath,
        navigateToParent,
        selectCurrentPath,
        browseSaveFolder,
        openSaveFolder
    }
}

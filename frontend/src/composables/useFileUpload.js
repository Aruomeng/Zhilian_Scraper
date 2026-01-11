/**
 * 文件上传 Composable
 * 处理关键词文件上传和管理
 */
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

export function useFileUpload() {
    // 关键词列表
    const keywordList = ref([])

    // 处理文件上传
    const handleFileUpload = (uploadFile) => {
        const file = uploadFile.raw

        if (!file) {
            ElMessage.error('请选择文件')
            return
        }

        const reader = new FileReader()

        reader.onload = (e) => {
            try {
                const content = e.target.result
                const keywords = content
                    .split('\n')
                    .map(line => line.trim())
                    .filter(line => line.length > 0)

                if (keywords.length === 0) {
                    ElMessage.warning('文件内容为空')
                    return
                }

                keywordList.value = keywords
                ElMessage.success(`成功加载 ${keywords.length} 个关键词`)
            } catch (error) {
                ElMessage.error('文件读取失败')
            }
        }

        reader.onerror = () => {
            ElMessage.error('文件读取失败')
        }

        reader.readAsText(file)
    }

    // 清空关键词列表
    const clearKeywordList = () => {
        keywordList.value = []
        ElMessage.info('关键词列表已清空')
    }

    return {
        keywordList,
        handleFileUpload,
        clearKeywordList
    }
}

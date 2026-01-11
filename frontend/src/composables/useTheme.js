/**
 * 主题切换 Composable
 * 管理深色模式状态和切换
 */
import { ref } from 'vue'

export function useTheme() {
    // 从localStorage获取初始状态
    const isDarkMode = ref(localStorage.getItem('darkMode') === 'true')

    // 切换深色模式
    const toggleDarkMode = () => {
        isDarkMode.value = !isDarkMode.value
        localStorage.setItem('darkMode', isDarkMode.value.toString())
    }

    return {
        isDarkMode,
        toggleDarkMode
    }
}

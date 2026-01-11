# 智联招聘爬虫 - Vue3 + Flask 版本

现代化的智联招聘职位爬虫，采用前后端分离架构。

## 项目结构

```
BossJob/
├── backend/                    # 后端服务
│   ├── app.py                 # Flask主程序
│   ├── scraper_service.py     # 爬虫服务封装
│   ├── zhaopin_scraper.py     # 爬虫核心（从根目录复制）
│   ├── zhaopin_config.py      # 配置文件（从根目录复制）
│   └── requirements.txt       # Python依赖
│
├── frontend/                   # 前端应用
│   ├── src/
│   │   ├── App.vue           # 主应用组件
│   │   └── main.js           # 入口文件
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── zhaopin_scraper.py         # 原始爬虫（保留）
├── zhaopin_config.py          # 原始配置（保留）
├── run_zhaopin_scraper.py     # CLI工具（保留）
├── batch_scrape.py            # 批量爬取（保留）
├── test_scraper.py            # 测试脚本（保留）
└── DATA/                      # 数据保存目录
```

## 技术栈

**后端**:
- Flask 3.0
- Flask-SocketIO 5.3
- Python 3.7+

**前端**:
- Vue 3
- Element Plus
- Vite
- Socket.IO Client

## 快速开始

### 1. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 安装前端依赖

```bash
cd frontend
npm install
```

### 3. 启动开发环境

**启动后端** (新终端):
```bash
cd backend
python app.py
```

后端服务运行在: `http://localhost:5001`

**启动前端** (新终端):
```bash
cd frontend
npm run dev
```

前端服务运行在: `http://localhost:3000`

### 4. 访问应用

打开浏览器访问: **http://localhost:3000**

## 功能特性

### ✨ 现代化界面
- 基于Element Plus的美观UI
- 左右分栏布局，信息一目了然
- 实时进度显示和日志输出

### 🚀 强大功能
- 支持22个城市的职位爬取
- 实时WebSocket通信
- 详细的页面级爬取日志
- 多格式导出（CSV/JSON/Excel）
- 灵活的保存路径选择

### 📊 实时反馈
- 每页爬取实时显示
- 进度条动态更新
- 彩色日志分级显示
- 完成通知提醒

## 支持城市

北京、深圳、天津、武汉、西安、成都、大连、长春、沈阳、南京、济南、青岛、杭州、苏州、无锡、宁波、重庆、郑州、长沙、福州、厦门、哈尔滨

## 使用说明

1. **输入关键词**: 如"Python开发"、"Java工程师"
2. **选择城市**: 可多选，至少选择一个
3. **设置页数**: 每城市爬取的页数（1-100页）
4. **选择路径**: 点击"浏览"选择保存目录，或手动输入
5. **选择格式**: CSV/JSON/Excel，可多选
6. **开始爬取**: 点击"开始爬取"按钮
7. **查看进度**: 实时查看日志和进度条

## 生产部署

### 构建前端

```bash
cd frontend
npm run build
```

构建后的文件位于 `frontend/dist`

### 启动生产服务

修改 `backend/app.py`，确保static_folder路径正确，然后：

```bash
cd backend
python app.py
```

访问 `http://localhost:5001` 即可使用生产版本。

## CLI工具（原始版本）

如果不想使用Web界面，仍可使用命令行工具：

```bash
# 单城市爬取
python run_zhaopin_scraper.py

# 批量爬取
python batch_scrape.py
```

## 常见问题

**Q: 端口5001被占用？**  
A: macOS的AirPlay可能占用5001端口，可以在系统设置中关闭，或修改`backend/app.py`中的端口号。

**Q: 前端无法连接后端？**  
A: 确保后端服务已启动，并检查`frontend/vite.config.js`中的代理配置。

**Q: 安装依赖失败？**  
A: 建议使用conda环境或虚拟环境，确保Python版本≥3.7，Node.js版本≥14。

## 开发说明

- 爬虫核心逻辑在 `backend/zhaopin_scraper.py`
- 后端API在 `backend/app.py`
- WebSocket通信在 `backend/scraper_service.py`
- 前端UI在 `frontend/src/App.vue`

## 许可

MIT License

## 作者

Built with ❤️ by Yuhang&Antigravity

# 智联招聘爬虫 - Vue3前后端分离版

## 项目启动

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

### 3. 启动后端服务
```bash
cd backend
python app.py
```
后端服务将运行在 `http://localhost:5000`

### 4. 启动前端开发服务器
```bash
cd frontend
npm run dev
```
前端服务将运行在 `http://localhost:3000`

## 生产部署

### 构建前端
```bash
cd frontend
npm run build
```

### 启动生产服务
```bash
cd backend
python app.py
```
访问 `http://localhost:5000` 即可使用

## 技术栈

- **前端**: Vue 3 + Element Plus + Vite
- **后端**: Flask + Flask-SocketIO
- **通信**: REST API + WebSocket

## 功能特性

- ✅ 现代化Element Plus UI
- ✅ 实时进度更新（WebSocket）
- ✅ 响应式设计
- ✅ 前后端完全分离
- ✅ 爬虫核心代码不变

"""
Flask后端API - 智联招聘爬虫服务
提供RESTful API和WebSocket实时通信
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import os
import threading
import uuid
from pathlib import Path
from datetime import datetime

from scraper_service import ScraperService

app = Flask(__name__, static_folder='../frontend/dist')
CORS(app)  # 允许跨域
socketio = SocketIO(app, cors_allowed_origins="*")

# 存储活动任务
active_tasks = {}
scraper_service = ScraperService(socketio)


@app.route('/')
def index():
    """服务前端静态文件"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """服务前端静态资源"""
    return send_from_directory(app.static_folder, path)


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'service': 'zhaopin-scraper',
        'version': '2.0.0'
    })


@app.route('/api/cities', methods=['GET'])
def get_cities():
    """获取城市列表"""
    from zhaopin_config import CITY_CODES
    
    cities = [
        {'name': name, 'code': code} 
        for name, code in CITY_CODES.items()
    ]
    
    return jsonify({
        'cities': cities,
        'total': len(cities)
    })


@app.route('/api/scrape/start', methods=['POST'])
def start_scrape():
    """开始爬取任务"""
    try:
        data = request.json
        
        # 支持单个关键词或批量关键词
        keywords = data.get('keywords', [])
        if not keywords:
            # 兼容旧版本单个关键词
            keyword = data.get('keyword', '').strip()
            if keyword:
                keywords = [keyword]
        
        if not keywords:
            return jsonify({'error': '请提供关键词'}), 400
        
        cities = data.get('cities', [])
        pages = data.get('pages', 10)
        save_path = data.get('save_path', './DATA')
        formats = data.get('formats', ['csv'])
        
        if not cities:
            return jsonify({'error': '请至少选择一个城市'}), 400
        
        # 生成任务ID
        task_id = str(uuid.uuid4())
        
        # 构建任务配置
        config = {
            'keywords': keywords,  # 关键词列表
            'cities': cities,
            'pages': pages,
            'save_path': save_path,
            'formats': formats
        }
        
        # 记录任务
        active_tasks[task_id] = {
            'id': task_id,
            'status': 'running',
            'keywords': keywords,
            'cities': [c['name'] for c in cities],
            'created_at': datetime.now().isoformat()
        }
        
        # 在后台线程中执行爬取任务
        thread = threading.Thread(
            target=scraper_service.run_scraping_task,
            args=(task_id, config)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'task_id': task_id,
            'message': f'任务已启动，将爬取{len(keywords)}个关键词 × {len(cities)}个城市'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/scrape/stop/<task_id>', methods=['POST'])
def stop_scrape(task_id):
    """停止爬取任务"""
    if task_id in active_tasks:
        scraper_service.stop_task(task_id)
        active_tasks[task_id]['status'] = 'stopped'
        
        return jsonify({
            'task_id': task_id,
            'status': 'stopped',
            'message': '爬取任务已停止'
        })
    else:
        return jsonify({'error': '任务不存在'}), 404


@app.route('/api/scrape/status/<task_id>', methods=['GET'])
def get_status(task_id):
    """获取任务状态"""
    if task_id in active_tasks:
        return jsonify(active_tasks[task_id])
    else:
        return jsonify({'error': '任务不存在'}), 404


@app.route('/api/scrape/tasks', methods=['GET'])
def get_tasks():
    """获取所有任务"""
    return jsonify({
        'tasks': list(active_tasks.values()),
        'total': len(active_tasks)
    })


@app.route('/api/list-directories', methods=['POST'])
def list_directories():
    """列出指定目录下的子目录"""
    try:
        data = request.json or {}
        current_path = data.get('path', str(Path.home()))
        
        # 确保路径存在
        path_obj = Path(current_path)
        if not path_obj.exists():
            path_obj = Path.home()
        
        # 获取当前路径信息
        result = {
            'current_path': str(path_obj),
            'parent_path': str(path_obj.parent) if path_obj.parent != path_obj else None,
            'directories': []
        }
        
        # 列出所有子目录
        try:
            for item in sorted(path_obj.iterdir()):
                if item.is_dir() and not item.name.startswith('.'):
                    result['directories'].append({
                        'name': item.name,
                        'path': str(item)
                    })
        except PermissionError:
            pass
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/common-paths', methods=['GET'])
def common_paths():
    """获取常用路径"""
    paths = {
        'home': str(Path.home()),
        'desktop': str(Path.home() / 'Desktop'),
        'documents': str(Path.home() / 'Documents'),
        'downloads': str(Path.home() / 'Downloads'),
        'current': str(Path.cwd()),
        'data': str(Path.cwd() / 'DATA')
    }
    
    return jsonify(paths)


@app.route('/api/open-folder', methods=['POST'])
def open_folder():
    """打开文件夹（在文件管理器中预览）"""
    import subprocess
    import platform
    
    try:
        data = request.json
        path = data.get('path', '').strip()
        
        if not path:
            return jsonify({'error': '路径不能为空'}), 400
        
        # 确保目录存在
        folder_path = Path(path)
        if not folder_path.exists():
            folder_path.mkdir(parents=True, exist_ok=True)
        
        # 根据操作系统选择命令
        system = platform.system()
        if system == 'Darwin':  # macOS
            subprocess.run(['open', str(folder_path)])
        elif system == 'Windows':
            subprocess.run(['explorer', str(folder_path)])
        else:  # Linux
            subprocess.run(['xdg-open', str(folder_path)])
        
        return jsonify({'message': '文件夹已打开', 'path': str(folder_path)})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/open-verification-url', methods=['POST'])
def open_verification_url():
    """在浏览器中打开验证URL"""
    import webbrowser
    
    try:
        data = request.json
        url = data.get('url', '')
        
        if not url:
            return jsonify({'error': 'URL不能为空'}), 400
        
        # 在系统浏览器中打开
        webbrowser.open(url)
        
        return jsonify({'message': 'URL已在浏览器中打开', 'url': url})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/verification-complete/<task_id>', methods=['POST'])
def verification_complete(task_id):
    """用户完成验证后调用"""
    try:
        if task_id not in active_tasks:
            return jsonify({'error': '任务不存在'}), 404
        
        # 获取scraper实例
        scraper = scraper_service.active_scrapers.get(task_id)
        if scraper:
            scraper.continue_after_verification()
            logger.info(f"Task {task_id}: 验证已确认，继续爬取")
        
        return jsonify({
            'message': '验证已确认，爬虫将继续运行',
            'task_id': task_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@socketio.on('connect')
def handle_connect():
    """WebSocket连接"""
    print(f'Client connected: {request.sid}')
    emit('connected', {'message': '已连接到服务器'})


@socketio.on('disconnect')
def handle_disconnect():
    """WebSocket断开"""
    print(f'Client disconnected: {request.sid}')


if __name__ == '__main__':
    # 确保DATA目录存在
    Path('DATA').mkdir(exist_ok=True)
    
    print('=' * 60)
    print('智联招聘爬虫服务启动')
    print('=' * 60)
    print('后端API: http://localhost:5001')
    print('WebSocket: ws://localhost:5001/socket.io')
    print('=' * 60)
    
    # 启动服务
    socketio.run(app, debug=True, host='0.0.0.0', port=5001, allow_unsafe_werkzeug=True)

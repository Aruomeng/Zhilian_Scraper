"""
Cookie管理工具函数
用于保存和加载验证后的Cookie
"""
import json
import os
from pathlib import Path

COOKIES_DIR = Path(__file__).parent / 'cookies'

def ensure_cookies_dir():
    """确保cookies目录存在"""
    COOKIES_DIR.mkdir(exist_ok=True)

def save_cookies(session, task_id):
    """
    保存Session的Cookie到文件
    
    Args:
        session: requests.Session对象
        task_id: 任务ID
        
    Returns:
        保存的文件路径
    """
    ensure_cookies_dir()
    
    cookies = session.cookies.get_dict()
    filepath = COOKIES_DIR / f'{task_id}.json'
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(cookies, f, indent=2)
    
    return str(filepath)

def load_cookies(session, task_id):
    """
    从文件加载Cookie到Session
    
    Args:
        session: requests.Session对象
        task_id: 任务ID
        
    Returns:
        是否成功加载
    """
    filepath = COOKIES_DIR / f'{task_id}.json'
    
    if not filepath.exists():
        return False
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            cookies = json.load(f)
        
        for name, value in cookies.items():
            session.cookies.set(name, value)
        
        return True
    except Exception as e:
        print(f"加载Cookie失败: {e}")
        return False

def delete_cookies(task_id):
    """删除指定任务的Cookie文件"""
    filepath = COOKIES_DIR / f'{task_id}.json'
    if filepath.exists():
        filepath.unlink()

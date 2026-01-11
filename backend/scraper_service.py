"""
爬虫服务封装
处理爬虫任务的执行和状态管理
"""

import time
from pathlib import Path
from datetime import datetime

from zhaopin_scraper import ZhaopinScraper


class ScraperService:
    """爬虫服务类"""
    
    def __init__(self, socketio):
        self.socketio = socketio
        self.stop_flags = {}  # 任务停止标志
        self.active_scrapers = {}  # 存储活跃的scraper实例
    
    def emit_log(self, task_id, message, level='INFO'):
        """发送日志到前端"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.socketio.emit('log', {
            'task_id': task_id,
            'message': message,
            'level': level,
            'timestamp': timestamp
        })
    
    def emit_progress(self, task_id, current, total, percentage):
        """发送进度到前端"""
        self.socketio.emit('progress', {
            'task_id': task_id,
            'current': current,
            'total': total,
            'percentage': percentage
        })
    
    def emit_stats(self, task_id, cities_done, cities_total, jobs_count):
        """发送统计信息到前端"""
        self.socketio.emit('stats', {
            'task_id': task_id,
            'cities_done': cities_done,
            'cities_total': cities_total,
            'jobs_count': jobs_count
        })
    
    def emit_status(self, task_id, status, color='info'):
        """发送状态到前端"""
        self.socketio.emit('status', {
            'task_id': task_id,
            'status': status,
            'color': color
        })
    
    def emit_complete(self, task_id, result):
        """发送完成信息到前端"""
        self.socketio.emit('complete', {
            'task_id': task_id,
            'result': result
        })
    
    def stop_task(self, task_id):
        """设置任务停止标志"""
        self.stop_flags[task_id] = True
    
    def should_stop(self, task_id):
        """检查是否应该停止"""
        return self.stop_flags.get(task_id, False)
    
    def run_scraping_task(self, task_id, config):
        """运行爬取任务（支持批量关键词）"""
        try:
            keywords = config.get('keywords', [])
            if not keywords:
                # 兼容旧版本
                keyword = config.get('keyword', '')
                if keyword:
                    keywords = [keyword]
            
            cities = config['cities']
            pages = config['pages']
            save_path = Path(config['save_path'])
            formats = config['formats']
            
            # 确保保存目录存在
            save_path.mkdir(parents=True, exist_ok=True)
            
            total_keywords = len(keywords)
            total_cities = len(cities)
            total_tasks = total_keywords * total_cities
            total_jobs = 0
            tasks_done = 0
            saved_files = []
            
            self.emit_log(task_id, f"🚀 开始批量爬取任务", "INFO")
            self.emit_log(task_id, f"📝 关键词数: {total_keywords}, 城市数: {total_cities}, 总任务: {total_tasks}", "INFO")
            self.emit_log(task_id, f"💾 保存路径: {save_path}", "INFO")
            self.emit_log(task_id, "=" * 50, "INFO")
            self.emit_status(task_id, "正在爬取...", "primary")
            
            # 遍历每个关键词
            for kw_idx, keyword in enumerate(keywords, 1):
                if self.should_stop(task_id):
                    self.emit_log(task_id, "⚠️ 爬取已被用户停止", "WARN")
                    break
                
                self.emit_log(task_id, "", "INFO")
                self.emit_log(task_id, f"🔍 [{kw_idx}/{total_keywords}] 关键词: {keyword}", "INFO")
                self.emit_log(task_id, "─" * 50, "INFO")
                
                # 遍历每个城市
                for city_idx, city_data in enumerate(cities, 1):
                    if self.should_stop(task_id):
                        self.emit_log(task_id, "⚠️ 用户请求停止", "WARN")
                        break
                    
                    city_name = city_data['name']
                    city_code = city_data['code']
                    
                    self.emit_log(task_id, f"", "INFO")
                    self.emit_log(task_id, f"📍 [{keyword}] 城市: {city_name} ({city_idx}/{total_cities})", "INFO")
                    self.emit_status(task_id, f"正在爬取: {keyword} - {city_name}", "primary")
                    
                    try:
                        # 创建爬虫实例
                        scraper = ZhaopinScraper(city_code, keyword, pages)
                        
                        # 存储scraper实例供API调用
                        self.active_scrapers[task_id] = scraper
                        
                        # 手动爬取每一页
                        city_jobs = []
                        for page in range(1, pages + 1):
                            if self.should_stop(task_id):
                                self.emit_log(task_id, "⚠️ 用户请求停止", "WARN")
                                break
                            
                            self.emit_log(task_id, f"  📄 正在爬取第 {page}/{pages} 页...", "INFO")
                            
                            # 爬取单页
                            page_jobs = scraper.scrape_page(page)
                            
                            # 检查是否遇到验证码
                            if page_jobs == 'CAPTCHA':
                                self.emit_log(task_id, "🔒 检测到验证码，需要人工验证", "WARN")
                                
                                # 发送验证码事件到前端
                                self.socketio.emit('captcha_required', {
                                    'task_id': task_id,
                                    'url': scraper.verification_url,
                                    'message': '请在浏览器中完成验证后点击继续'
                                })
                                
                                # 等待用户验证
                                while scraper.waiting_for_verification:
                                    if self.should_stop(task_id):
                                        self.emit_log(task_id, "⚠️ 用户取消", "WARN")
                                        break
                                    import time
                                    time.sleep(1)
                                
                                if self.should_stop(task_id):
                                    break
                                
                                # 验证完成，重试当前页
                                self.emit_log(task_id, "✅ 验证完成，重试当前页", "SUCCESS")
                                page_jobs = scraper.scrape_page(page)
                            
                            if page_jobs and page_jobs != 'CAPTCHA':
                                city_jobs.extend(page_jobs)
                                self.emit_log(task_id, f"  ✓ 第 {page} 页完成，获取 {len(page_jobs)} 条职位", "SUCCESS")
                            else:
                                self.emit_log(task_id, f"  ⚠ 第 {page} 页无数据，停止该城市爬取", "WARN")
                                break
                            
                            # 延迟（由scraper的_smart_delay处理）
                        
                        # 保存数据
                        scraper.all_jobs = city_jobs
                        
                        if city_jobs:
                            # 生成文件名
                            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                            base_filename = f"zhaopin_{city_name}_{keyword}_{timestamp}"
                            
                            # 保存各种格式
                            city_files = []
                            if 'csv' in formats:
                                csv_file = scraper.save_to_csv(f"{base_filename}.csv", save_dir=str(save_path))
                                city_files.append(csv_file)
                            
                            if 'json' in formats:
                                json_file = scraper.save_to_json(f"{base_filename}.json", save_dir=str(save_path))
                                city_files.append(json_file)
                            
                            if 'excel' in formats:
                                excel_file = scraper.save_to_excel(f"{base_filename}.xlsx", save_dir=str(save_path))
                                city_files.append(excel_file)
                            
                            total_jobs += len(city_jobs)
                            tasks_done += 1
                            saved_files.extend(city_files)
                            
                            self.emit_log(task_id, f"✅ {city_name} 完成! 共获取 {len(city_jobs)} 条职位", "SUCCESS")
                            for file in city_files:
                                self.emit_log(task_id, f"  💾 已保存: {Path(file).name}", "INFO")
                        else:
                            self.emit_log(task_id, f"❌ {city_name} 未获取到任何数据", "WARN")
                            tasks_done += 1
                        
                    except Exception as e:
                        self.emit_log(task_id, f"❌ {city_name} 爬取失败: {e}", "ERROR")
                        tasks_done += 1
                    
                    # 更新进度
                    percentage = (tasks_done / total_tasks) * 100
                    self.emit_progress(task_id, tasks_done, total_tasks, percentage)
                    self.emit_stats(task_id, tasks_done, total_tasks, total_jobs)
            
            # 完成
            if not self.should_stop(task_id):
                self.emit_log(task_id, "", "INFO")
                self.emit_log(task_id, "=" * 50, "INFO")
                self.emit_log(task_id, f"🎉 批量爬取任务完成!", "SUCCESS")
                self.emit_log(task_id, f"📊 成功: {tasks_done}/{total_tasks} 任务, 共 {total_jobs} 条职位", "SUCCESS")
                self.emit_status(task_id, "完成", "success")
                
                self.emit_complete(task_id, {
                    'cities_done': tasks_done,
                    'cities_total': total_tasks,
                    'total_jobs': total_jobs,
                    'files': saved_files
                })
            else:
                self.emit_status(task_id, "已停止", "warning")
            
        except Exception as e:
            self.emit_log(task_id, f"💥 发生错误: {e}", "ERROR")
            self.emit_status(task_id, "错误", "danger")
        
        finally:
            # 清理停止标志
            if task_id in self.stop_flags:
                del self.stop_flags[task_id]

"""
智联招聘职位爬虫主程序
通过POST请求获取职位数据并保存
"""

import requests
import json
import time
import random
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional, Union
import logging
from pathlib import Path

from zhaopin_config import (
    CITY_CODES, DEFAULT_CONFIG, API_CONFIG, 
    HEADERS, FIELD_MAPPING
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ZhaopinScraper:
    """智联招聘职位爬虫类（增强安全版）"""
    
    # User-Agent池（模拟不同浏览器）
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    ]
    
    def __init__(self, city_code: str, keyword: str, pages: int = 10):
        """
        初始化爬虫
        
        Args:
            city_code: 城市代码
            keyword: 搜索关键词
            pages: 爬取页数
        """
        self.city_code = city_code
        self.keyword = keyword
        self.pages = pages
        self.session = requests.Session()
        
        # 随机选择User-Agent
        self.session.headers.update({
            **HEADERS,
            'User-Agent': random.choice(self.USER_AGENTS)
        })
        
        self.all_jobs = []
        
        # 安全机制
        self.user_agents = self.USER_AGENTS.copy()
        self.current_ua_index = 0
        self.request_count = 0  # 请求计数
        self.error_count = 0    # 错误计数
        self.last_request_time = 0  # 上次请求时间
        
        # 安全参数
        self.max_errors = 10  # 最大连续错误数 (从5改为10)
        self.min_interval = 1.5  # 最小请求间隔（秒）
        self.max_retries = 3  # 最大重试次数
        
        # 验证码处理
        self.manual_mode = True  # 开启人工验证模式
        self.captcha_detected = False
        self.verification_url = None
        self.waiting_for_verification = False
        
        logger.info(f"爬虫初始化完成，User-Agent: {self.session.headers['User-Agent'][:50]}...")
        
    def build_referer(self, page: int = 1) -> str:
        """
        构建Referer URL
        
        Args:
            page: 页码
            
        Returns:
            完整的Referer URL
        """
        # 注意：这里keyword编码可能需要特殊处理
        # 暂时使用原始keyword，实际使用时可能需要调整
        return f"https://www.zhaopin.com/sou/jl{self.city_code}/kw{self.keyword}/p{page}"
    
    def build_request_params(self, page: int) -> Dict:
        """
        构建请求参数
        
        Args:
            page: 页码
            
        Returns:
            请求参数字典
        """
        # 这些参数可能需要从页面动态获取或通过算法生成
        # 这里提供基础实现，实际使用时可能需要调整
        return {
            'at': '',  # 可能需要从cookie或页面获取
            'rt': '',  # 可能需要从cookie或页面获取
            '_v': '0.95998449',
            'x-zp-page-request-id': self._generate_request_id(),
            'x-zp-client-id': self._generate_client_id(),
        }
    
    def build_post_data(self, page: int) -> Dict:
        """
        构建POST请求数据
        
        Args:
            page: 页码
            
        Returns:
            POST数据字典
        """
        return {
            "S_SOU_FULL_INDEX": self.keyword,  # 搜索关键词
            "S_SOU_WORK_CITY": self.city_code,  # 城市代码
            "order": 2,  # 排序方式：2=薪酬最高, 11=智能匹配
            "pageSize": 60,  # 每页数量
            "pageIndex": page,  # 页码
            "eventScenario": "pcSearchedSouSearch",
            "anonymous": 1,
            "platform": 13,
            "version": "0.0.0"
        }
    
    def _generate_request_id(self) -> str:
        """生成请求ID（模拟）"""
        timestamp = int(time.time() * 1000)
        random_part = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        return f"{random.randint(10000000, 99999999)}-{timestamp}-{random_part}"
    
    def _generate_client_id(self) -> str:
        """生成客户端ID（模拟）"""
        import uuid
        return str(uuid.uuid4())
    
    def _smart_delay(self, base_delay: float = None):
        """
        智能延迟：确保请求间隔，防止频率过高
        
        Args:
            base_delay: 基础延迟时间（秒），如果为None则使用配置
        """
        if base_delay is None:
            base_delay = random.uniform(
                DEFAULT_CONFIG['min_delay'],
                DEFAULT_CONFIG['max_delay']
            )
        
        # 计算距离上次请求的时间
        if self.last_request_time > 0:
            elapsed = time.time() - self.last_request_time
            if elapsed < self.min_interval:
                # 如果间隔太短，额外等待
                extra_wait = self.min_interval - elapsed
                time.sleep(extra_wait)
        
        # 基础延迟（带随机波动）
        actual_delay = base_delay * random.uniform(0.8, 1.2)
        time.sleep(actual_delay)
        
        self.last_request_time = time.time()
    
    def _check_response_safety(self, response) -> Union[bool, str]:
        """
        检查响应是否安全（检测反爬虫）
        
        Returns:
            True表示安全，'CAPTCHA'表示检测到验证码，False表示其他错误
        """
        # 检查状态码
        if response.status_code == 403:
            logger.error("❌ 403 Forbidden - 可能被反爬虫系统检测")
            return False
        
        if response.status_code == 429:
            logger.error("❌ 429 Too Many Requests - 请求过于频繁")
            return False
        
        # 检查响应内容
        text_lower = response.text.lower()
        
        # 检测验证码
        if '验证码' in response.text or 'captcha' in text_lower or 'verify' in text_lower:
            if self.manual_mode:
                logger.warning("🔒 检测到验证码要求")
                self.captcha_detected = True
                self.verification_url = response.url
                self.waiting_for_verification = True
                return 'CAPTCHA'  # 返回特殊状态
            else:
                logger.error("❌ 检测到验证码要求")
                return False
        
        # 检测错误码
        try:
            data = response.json()
            code = data.get('code', 200)
            if code != 200:
                logger.error(f"❌ 响应错误码: {code}")
                return False
        except:
            pass
        
        return True
    
    def _rotate_user_agent(self):
        """轮换User-Agent"""
        old_ua = self.session.headers.get('User-Agent', '')[:30]
        new_ua = random.choice(self.USER_AGENTS)
        self.session.headers['User-Agent'] = new_ua
        logger.info(f"🔄 User-Agent已轮换: {old_ua}... -> {new_ua[:30]}...")
    
    def extract_job_data(self, job_item: Dict) -> Dict:
        """
        从职位项中提取所需数据
        
        Args:
            job_item: 单个职位的原始数据
            
        Returns:
            提取后的职位数据字典
        """
        try:
            # 提取技能标签 - 用逗号分隔
            skills = job_item.get('jobSkillTags', [])
            skill_names = [skill.get('name', '') for skill in skills if isinstance(skill, dict)]
            skill_str = ','.join(skill_names) if skill_names else ''
            
            # 提取职位名称 - 尝试多个字段
            job_name = job_item.get('name', '') or job_item.get('jobName', '') or job_item.get('positionName', '')
            
            # 如果第一条数据，打印调试信息
            if not hasattr(self, '_debug_printed'):
                self._debug_printed = True
                logger.info(f"调试: job_item的所有键: {list(job_item.keys())}")
                logger.info(f"调试: 职位名称 = {job_name}")
            
            # 提取所有字段（移除福利字段）
            job_data = {
                '职位': job_name,
                '城市': job_item.get('workCity', ''),
                '公司': job_item.get('companyName', ''),
                '学历': job_item.get('education', ''),
                '经验': job_item.get('workingExp', ''),
                '技能': skill_str,  # 逗号分隔
                '薪资': job_item.get('salary60', ''),
                '工作描述': job_item.get('jobSummary', ''),
                '行业': job_item.get('industryName', ''),
                '职位URL': job_item.get('positionUrl', ''),
                '公司规模': job_item.get('companySize', ''),
                '发布时间': job_item.get('publishTime', ''),
            }
            
            return job_data
            
        except Exception as e:
            logger.error(f"提取职位数据失败: {e}")
            return {}
    
    def scrape_page(self, page: int) -> List[Dict]:
        """
        爬取单页数据（增强安全版）
        
        Args:
            page: 页码
            
        Returns:
            职位数据列表
        """
        logger.info(f"正在爬取第 {page} 页...")
        
        # 重试逻辑
        for retry in range(self.max_retries):
            try:
                # 智能延迟
                if self.request_count > 0:
                    self._smart_delay()
                
                # 每10个请求轮换一次User-Agent
                if self.request_count > 0 and self.request_count % 10 == 0:
                    self._rotate_user_agent()
                
                # 更新Referer
                import urllib.parse
                encoded_keyword = urllib.parse.quote(self.keyword, safe='')
                referer = f"https://www.zhaopin.com/sou/jl{self.city_code}/kw{encoded_keyword}/p{page}"
                
                self.session.headers.update({
                    'Referer': referer
                })
                
                # 构建URL和数据
                url = API_CONFIG['base_url']
                params = self.build_request_params(page)
                post_data = self.build_post_data(page)
                
                # 发送请求
                response = self.session.post(
                    url,
                    params=params,
                    json=post_data,
                    timeout=DEFAULT_CONFIG['timeout']
                )
                
                self.request_count += 1
                
                # 安全检查
                if not self._check_response_safety(response):
                    logger.error(f"⚠️ 安全检查未通过，停止爬取")
                    self.error_count += 1
                    if self.error_count >= self.max_errors:
                        logger.error(f"❌ 错误次数过多({self.error_count})，强制停止")
                        return []
                    continue
                
                # 检查响应状态
                response.raise_for_status()
                
                # 解析JSON
                data = response.json()
                
                # 检查响应代码
                if data.get('code') != 200:
                    logger.warning(f"第 {page} 页返回非200状态码: {data.get('code')}")
                    if retry < self.max_retries - 1:
                        logger.info(f"🔄 重试 {retry + 1}/{self.max_retries}")
                        time.sleep(2 * (retry + 1))  # 递增延迟
                        continue
                    return []
                
                # 提取职位列表
                job_list = data.get('data', {}).get('list', [])
                
                if not job_list:
                    logger.info(f"第 {page} 页没有数据")
                    return []
                
                # 提取数据
                page_jobs = []
                for job_item in job_list:
                    job_data = self.extract_job_data(job_item)
                    if job_data:
                        page_jobs.append(job_data)
                
                # 重置错误计数
                self.error_count = 0
                
                logger.info(f"✓ 第 {page} 页成功获取 {len(page_jobs)} 条职位")
                return page_jobs
                
            except requests.exceptions.Timeout:
                logger.warning(f"⏱️ 第 {page} 页请求超时")
                if retry < self.max_retries - 1:
                    logger.info(f"🔄 重试 {retry + 1}/{self.max_retries}")
                    time.sleep(3 * (retry + 1))
                    continue
                    
            except requests.exceptions.RequestException as e:
                logger.error(f"第 {page} 页请求失败: {e}")
                if retry < self.max_retries - 1:
                    logger.info(f"🔄 重试 {retry + 1}/{self.max_retries}")
                    time.sleep(2 * (retry + 1))
                    continue
                    
            except json.JSONDecodeError as e:
                logger.error(f"第 {page} 页JSON解析失败: {e}")
                if retry < self.max_retries - 1:
                    logger.info(f"🔄 重试 {retry + 1}/{self.max_retries}")
                    time.sleep(2 * (retry + 1))
                    continue
                    
            except Exception as e:
                logger.error(f"第 {page} 页发生未知错误: {e}")
                if retry < self.max_retries - 1:
                    logger.info(f"🔄 重试 {retry + 1}/{self.max_retries}")
                    time.sleep(2 * (retry + 1))
                    continue
        
        # 所有重试都失败
        self.error_count += 1
        logger.error(f"❌ 第 {page} 页所有重试均失败")
        return []
    
    def scrape_all(self) -> List[Dict]:
        """
        爬取所有页面数据
        
        Returns:
            所有职位数据列表
        """
        logger.info(f"开始爬取，城市代码: {self.city_code}, 关键词: {self.keyword}, 最大页数: {self.max_pages}")
        
        self.all_jobs = []
        
        for page in range(1, self.max_pages + 1):
            # 检查错误计数
            if self.error_count >= self.max_errors:
                logger.error(f"❌ 错误次数过多，停止爬取")
                break
            
            # 爬取当前页
            page_jobs = self.scrape_page(page)
            
            if not page_jobs:
                logger.info(f"第 {page} 页无数据，停止爬取")
                break
            
            # 添加到总列表
            self.all_jobs.extend(page_jobs)
        
        logger.info(f"爬取完成！共获取 {len(self.all_jobs)} 条职位信息")
        logger.info(f"📊 请求统计: 总请求 {self.request_count} 次，错误 {self.error_count} 次")
        return self.all_jobs
    
    def save_to_csv(self, filename: Optional[str] = None, save_dir: Optional[str] = None) -> str:
        """
        保存数据为CSV格式
        
        Args:
            filename: 文件名，如果为None则自动生成
            save_dir: 保存目录，如果为None则使用DATA目录
            
        Returns:
            保存的文件路径
        """
        if not self.all_jobs:
            logger.warning("没有数据可保存")
            return ""
        
        # 生成文件名
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"zhaopin_{self.keyword}_{timestamp}.csv"
        
        # 确定保存目录
        if save_dir is None:
            data_dir = Path('DATA')
        else:
            data_dir = Path(save_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = data_dir / filename
        
        # 保存为CSV
        df = pd.DataFrame(self.all_jobs)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        
        logger.info(f"数据已保存到: {filepath}")
        return str(filepath)
    
    def save_to_json(self, filename: Optional[str] = None, save_dir: Optional[str] = None) -> str:
        """
        保存数据为JSON格式
        
        Args:
            filename: 文件名，如果为None则自动生成
            save_dir: 保存目录，如果为None则使用DATA目录
            
        Returns:
            保存的文件路径
        """
        if not self.all_jobs:
            logger.warning("没有数据可保存")
            return ""
        
        # 生成文件名
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"zhaopin_{self.keyword}_{timestamp}.json"
        
        # 确定保存目录
        if save_dir is None:
            data_dir = Path('DATA')
        else:
            data_dir = Path(save_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = data_dir / filename
        
        # 保存为JSON
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.all_jobs, f, ensure_ascii=False, indent=2)
        
        logger.info(f"数据已保存到: {filepath}")
        return str(filepath)
    
    def save_to_excel(self, filename: Optional[str] = None, save_dir: Optional[str] = None) -> str:
        """
        保存数据为Excel格式
        
        Args:
            filename: 文件名，如果为None则自动生成
            save_dir: 保存目录，如果为None则使用DATA目录
            
        Returns:
            保存的文件路径
        """
        if not self.all_jobs:
            logger.warning("没有数据可保存")
            return ""
        
        # 生成文件名
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"zhaopin_{self.keyword}_{timestamp}.xlsx"
        
        # 确定保存目录
        if save_dir is None:
            data_dir = Path('DATA')
        else:
            data_dir = Path(save_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = data_dir / filename
        
        # 保存为Excel
        df = pd.DataFrame(self.all_jobs)
        df.to_excel(filepath, index=False, engine='openpyxl')
        
        logger.info(f"数据已保存到: {filepath}")
        return str(filepath)


if __name__ == "__main__":
    # 测试代码
    scraper = ZhaopinScraper(city_code='530', keyword='Python开发', pages=2)
    scraper.scrape_all()
    scraper.save_to_csv()
    scraper.save_to_json()


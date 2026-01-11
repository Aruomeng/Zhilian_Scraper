"""
智联招聘爬虫配置文件
包含城市代码映射、默认参数等配置信息
"""

# 城市代码映射
CITY_CODES = {
    '北京': '530',
    '深圳': '765',
    '天津': '531',
    '武汉': '736',
    '西安': '854',
    '成都': '801',
    '大连': '565',
    '长春': '604',
    '沈阳': '602',
    '南京': '635',
    '济南': '613',
    '青岛': '609',
    '杭州': '653',
    '苏州': '621',
    '无锡': '625',
    '宁波': '662',
    '重庆': '551',
    '郑州': '719',
    '长沙': '749',
    '福州': '671',
    '厦门': '682',
    '哈尔滨': '600',
}

# 默认请求配置
DEFAULT_CONFIG = {
    'timeout': 30,  # 请求超时时间（秒）
    'max_retries': 3,  # 最大重试次数
    'retry_delay': 2,  # 重试延迟（秒）
    'min_delay': 2,  # 最小请求间隔（秒）
    'max_delay': 5,  # 最大请求间隔（秒）
    'max_pages': 10,  # 默认最大爬取页数
}

# API配置
API_CONFIG = {
    'base_url': 'https://fe-api.zhaopin.com/c/i/search/positions',
    'page_url': 'https://www.zhaopin.com/sou',
}

# 请求头配置
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'Content-Type': 'application/json;charset=UTF-8',
    'Origin': 'https://www.zhaopin.com',
    'Referer': 'https://www.zhaopin.com/',
    'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
    'Sec-Ch-Ua-Mobile': '?0',
    'Sec-Ch-Ua-Platform': '"macOS"',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-site',
    # 智联招聘特定headers
    'x-zp-business-system': '1',
    'x-zp-page-code': '4019',
    'x-zp-platform': '13',
}

# 数据字段映射
FIELD_MAPPING = {
    '职位': 'jobName',  # 修正字段名
    '城市': 'workCity',
    '公司': 'companyName',
    '学历': 'education',
    '经验': 'workingExp',
    '技能': 'jobSkillTags',  # 数组，将用逗号连接
    '薪资': 'salary60',
    '工作描述': 'jobSummary',
    '行业': 'industryName',
}

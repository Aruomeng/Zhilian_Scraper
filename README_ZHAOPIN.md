# 智联招聘职位爬虫使用说明

## 项目简介

这是一个自动化爬取智联招聘（Zhaopin）职位信息的Python爬虫工具。支持按城市、关键词搜索职位，并将数据保存为CSV、JSON或Excel格式。

## 功能特点

- ✅ 支持多城市搜索
- ✅ 自定义搜索关键词
- ✅ 多页数据爬取
- ✅ 智能反爬虫策略（随机延迟、请求头模拟）
- ✅ 多种数据格式导出（CSV、JSON、Excel）
- ✅ 详细的日志记录
- ✅ 错误处理和重试机制

## 爬取字段

| 字段名 | 说明 |
|--------|------|
| 职位 | 职位名称 |
| 城市 | 工作城市 |
| 公司 | 公司名称 |
| 学历 | 学历要求 |
| 经验 | 工作经验要求 |
| 技能 | 技能标签（空格分隔） |
| 薪资 | 薪资范围 |
| 福利 | 福利标签（空格分隔） |
| 工作描述 | 职位描述 |
| 行业 | 所属行业 |
| 职位URL | 职位详情链接 |
| 公司规模 | 公司规模 |
| 发布时间 | 发布时间 |

## 环境要求

- Python 3.7+
- 依赖库：
  - requests
  - pandas
  - openpyxl（如需导出Excel）

## 安装依赖

```bash
pip install requests pandas openpyxl
```

## 使用方法

### 1. 命令行方式（推荐）

#### 基本用法

```bash
# 爬取北京的Python开发职位，前3页
python run_zhaopin_scraper.py --city 530 --keyword "Python开发" --pages 3

# 使用城市名称
python run_zhaopin_scraper.py --city-name 北京 --keyword "Java开发" --pages 5

# 保存为多种格式
python run_zhaopin_scraper.py --city 530 --keyword "前端开发" --format csv,json,excel

# 指定输出文件名
python run_zhaopin_scraper.py --city 530 --keyword "数据分析" --output my_jobs
```

#### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--city` | 城市代码 | `--city 530` |
| `--city-name` | 城市名称 | `--city-name 北京` |
| `--keyword` | 搜索关键词 | `--keyword "Python开发"` |
| `--pages` | 最大爬取页数 | `--pages 5` |
| `--format` | 保存格式 | `--format csv,json,excel` |
| `--output` | 输出文件名（不含扩展名） | `--output jobs_data` |

#### 城市代码对照表

| 城市 | 代码 | 城市 | 代码 |
|------|------|------|------|
| 北京 | 530 | 上海 | 538 |
| 广州 | 763 | 深圳 | 765 |
| 杭州 | 653 | 成都 | 801 |
| 武汉 | 736 | 西安 | 854 |
| 南京 | 635 | 重庆 | 854 |
| 苏州 | 621 | 天津 | 531 |

### 2. Python脚本方式

```python
from zhaopin_scraper import ZhaopinScraper

# 创建爬虫实例
scraper = ZhaopinScraper(
    city_code='530',      # 北京
    keyword='Python开发',
    max_pages=5           # 爬取5页
)

# 执行爬取
jobs = scraper.scrape_all()

# 保存数据
scraper.save_to_csv('beijing_python_jobs.csv')
scraper.save_to_json('beijing_python_jobs.json')
scraper.save_to_excel('beijing_python_jobs.xlsx')

# 访问数据
print(f"共爬取 {len(jobs)} 条职位信息")
for job in jobs[:5]:  # 打印前5条
    print(f"{job['职位']} - {job['公司']} - {job['薪资']}")
```

## 数据存储

所有数据文件保存在 `DATA/` 目录下：

- **CSV格式**: 适合导入数据库或进行数据分析
- **JSON格式**: 保留完整数据结构
- **Excel格式**: 便于人工查看和筛选

## 配置说明

可以在 `zhaopin_config.py` 中修改配置：

```python
DEFAULT_CONFIG = {
    'timeout': 30,        # 请求超时时间（秒）
    'max_retries': 3,     # 最大重试次数
    'retry_delay': 2,     # 重试延迟（秒）
    'min_delay': 2,       # 最小请求间隔（秒）
    'max_delay': 5,       # 最大请求间隔（秒）
    'max_pages': 10,      # 默认最大爬取页数
}
```

## 注意事项

1. **请求频率**: 爬虫已内置随机延迟，避免频繁请求被封禁
2. **数据准确性**: 爬取的数据仅供参考，以实际网页显示为准
3. **反爬虫**: 如遇到验证码或IP封禁，请稍后再试
4. **网络问题**: 确保网络连接正常，可能需要代理访问
5. **API变化**: 智联招聘可能调整API，如遇问题请更新代码

## 常见问题

### Q: 爬取失败或返回空数据？

A: 可能原因：
- 城市代码或关键词不正确
- API接口发生变化
- 被网站反爬虫机制拦截
- 网络连接问题

解决方法：
- 检查参数是否正确
- 查看日志输出的具体错误信息
- 尝试降低爬取频率（增加延迟时间）
- 使用浏览器开发者工具抓包，对比实际请求

### Q: 如何获取更多城市代码？

A: 在浏览器访问智联招聘，搜索职位后查看URL：
```
https://www.zhaopin.com/sou/jl<城市代码>/...
```
将该城市代码添加到 `zhaopin_config.py` 的 `CITY_CODES` 字典中。

### Q: 如何添加更多爬取字段？

A: 在 `zhaopin_scraper.py` 的 `extract_job_data` 方法中添加：
```python
job_data = {
    # 现有字段...
    '新字段': job_item.get('新字段的key', ''),
}
```

## 数据处理示例

爬取完成后，可以使用现有的 `data_clean.py` 进行数据清洗：

```bash
# 1. 爬取数据
python run_zhaopin_scraper.py --city 530 --keyword "Java开发" --pages 5

# 2. 重命名生成的CSV文件为 bossData.xlsx（或修改data_clean.py中的文件名）

# 3. 运行数据清洗脚本
cd main
python data_clean.py
```

## 许可证

本项目仅供学习交流使用，请勿用于商业目的。使用时请遵守智联招聘的使用条款和robots协议。

## 更新日志

- **v1.0** (2026-01-11)
  - 初始版本
  - 支持基本职位爬取功能
  - 支持CSV/JSON/Excel导出
  - 命令行接口

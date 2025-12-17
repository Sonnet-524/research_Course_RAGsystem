from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import pandas as pd
from datetime import datetime, timedelta
import chromedriver_autoinstaller

class EastMoneyCrawler:
    def __init__(self):

        chromedriver_autoinstaller.install()
        
        # 设置Chrome选项
        chrome_options = Options()
        # chrome_options.add_argument('--headless')  # 先注释掉，方便调试
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        chrome_options.add_argument('--window-size=1920,1080')
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 10)

    def get_news_content(self, news_url):
        #获取单篇新闻的正文内容（过滤无关信息）
        try:
            # 使用新标签页打开，避免影响主页面
            original_window = self.driver.current_window_handle
            self.driver.execute_script("window.open('');")
            self.driver.switch_to.window(self.driver.window_handles[-1])
            
            self.driver.get(news_url)
            time.sleep(2)  # 等待页面加载
            
            content = ""
            try:

                content_elems = self.driver.find_elements(By.CSS_SELECTOR, ".txtinfos p")
                if content_elems:
                    paragraphs = []
                    for p in content_elems:
                        text = p.text.strip()
                        # 过滤掉太短的段落和包含股票相关关键词的段落
                        if (len(text) > 10 and 
                            not any(keyword in text for keyword in ['K线图', '涨跌幅', '成交量', '市盈率', '总市值', 
                                                                   '换手率', '涨跌额', '相关股票', '相关板块', '查询该股行情',
                                                                   '实时资金流向', '深度数据揭秘', '进入宁德时代吧'])):
                            paragraphs.append(text)
                    content = '\n'.join(paragraphs)
                
                if not content:
                    content_elem = self.driver.find_element(By.CSS_SELECTOR, ".txtinfos")
                    full_text = content_elem.text.strip()
                    # 清理股票数据等无关内容
                    lines = full_text.split('\n')
                    cleaned_lines = []
                    for line in lines:
                        line = line.strip()
                        if (len(line) > 10 and 
                            not any(keyword in line for keyword in ['K线图', '涨跌额', '成交量', '换手率', '市盈率', 
                                                                   '总市值', '相关股票', '相关板块', '最新价：', '特色数据',
                                                                   '资金流向', '公告', '个股日历', '核心题材'])):
                            cleaned_lines.append(line)
                    content = '\n'.join(cleaned_lines)
                    
            except Exception as e:
                print(f"提取正文内容失败: {e}")
            
            # 关闭新标签页并切换回原页面
            self.driver.close()
            self.driver.switch_to.window(original_window)
            
            return content
            
        except Exception as e:
            print(f"获取新闻正文失败 {news_url}: {e}")
            # 确保无论如何都回到原窗口
            try:
                self.driver.switch_to.window(original_window)
            except:
                pass
            return ""

    def crawl_news(self, keyword="宁德时代", months=3, max_news=100):
        #爬取指定关键词的新闻
        all_news = []
        url = f"https://so.eastmoney.com/news/s?keyword={keyword}"
        
        print(f"开始爬取: {url}")
        self.driver.get(url)
        
        # 等待页面加载
        time.sleep(5)
        
        page_num = 1
        max_pages = 20  # 最大页数限制
        
        while page_num <= max_pages and len(all_news) < max_news:
            print(f"正在处理第 {page_num} 页...")
            
            # 等待新闻列表加载
            try:
                news_container = self.wait.until(
                    EC.presence_of_element_located((By.CLASS_NAME, "news_list"))
                )
            except Exception as e:
                print(f"找不到新闻列表: {e}")
                break
            
            # 提取当前页的新闻
            page_news = self.extract_news_from_page()
            print(f"第 {page_num} 页找到 {len(page_news)} 条新闻")
            
            if not page_news:
                print("当前页没有找到新闻，停止爬取")
                break
                
            all_news.extend(page_news)
            
            # 如果已达到最大新闻数量，停止爬取
            if len(all_news) >= max_news:
                print(f"已达到最大新闻数量 {max_news}，停止爬取")
                break
            
            # 翻页
            if not self.go_to_next_page(page_num + 1):
                print("无法翻页，停止爬取")
                break
                
            page_num += 1
            time.sleep(3)
        
        # 统一过滤和时间排序
        filtered_news = self.filter_and_sort_news(all_news, months)
        
        # 确保不超过最大数量
        if len(filtered_news) > max_news:
            filtered_news = filtered_news[:max_news]
            
        return filtered_news

    def extract_news_from_page(self):
        """从当前页面提取新闻数据"""
        news_list = []
        
        try:
            news_items = self.driver.find_elements(By.CLASS_NAME, "news_item")
            print(f"找到 {len(news_items)} 个新闻项")
            
            for index, item in enumerate(news_items):
                try:
                    # 提取标题和链接
                    title_elem = None
                    try:
                        title_elem = item.find_element(By.CSS_SELECTOR, "a")
                    except:
                        try:
                            title_elem = item.find_element(By.CSS_SELECTOR, ".news_item_t a")
                        except:
                            pass
                    
                    if title_elem:
                        title = title_elem.text.strip()
                        link = title_elem.get_attribute("href")
                        if not title:  # 如果标题为空，跳过
                            continue
                    else:
                        print(f"第 {index+1} 条新闻找不到标题")
                        continue
                    
                    # 提取时间
                    time_text = "未知时间"
                    try:
                        time_elem = item.find_element(By.CLASS_NAME, "news_item_time")
                        time_text = time_elem.text.strip().rstrip(' -')  # 清理时间格式
                    except Exception as e:
                        print(f"提取时间失败: {e}")
                    
                    # 获取新闻正文
                    print(f"  正在获取正文... ({index + 1}/{len(news_items)})")
                    content = self.get_news_content(link)
                    time.sleep(1)  # 添加延迟避免请求过快
                    
                    news_data = {
                        'title': title,
                        'link': link,
                        'publish_time': time_text,
                        'content': content,
                        'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }

                    news_list.append(news_data)
                    print(f"  - 提取: {title[:30]}... | 时间: {time_text}")
                    
                except Exception as e:
                    print(f"提取第 {index+1} 条新闻时出错: {e}")
                    continue
                    
        except Exception as e:
            print(f"提取新闻列表时出错: {e}")
        
        return news_list

    def filter_and_sort_news(self, news_list, months):
        """过滤和排序新闻数据"""
        if not news_list:
            return []
        
        cutoff_date = datetime.now() - timedelta(days=30*months)
        print(f"过滤时间点: {cutoff_date.strftime('%Y-%m-%d')}")
        
        valid_news = []
        
        for news in news_list:
            time_str = news['publish_time']
            
            # 跳过未知时间的新闻
            if time_str == "未知时间":
                continue
                
            try:
                # 解析时间
                news_time = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')
                
                # 过滤三个月内的新闻
                if news_time >= cutoff_date:
                    news['datetime'] = news_time
                    valid_news.append(news)
                    
            except ValueError as e:
                print(f"时间解析失败: {time_str}, 错误: {e}")
                continue
        
        # 按时间倒序排序（最新的在前）
        valid_news.sort(key=lambda x: x['datetime'], reverse=True)
        
        # 移除临时的datetime字段
        for news in valid_news:
            del news['datetime']
        
        print(f"时间过滤后剩余 {len(valid_news)} 条新闻")
        return valid_news

    def go_to_next_page(self, next_page_num):
        """翻到下一页"""
        try:
            # 根据你提供的翻页结构，直接点击页码
            page_selector = f"a[data-pi='{next_page_num}']"
            
            try:
                next_page_btn = self.driver.find_element(By.CSS_SELECTOR, page_selector)
                if next_page_btn.is_enabled() and next_page_btn.is_displayed():
                    self.driver.execute_script("arguments[0].click();", next_page_btn)
                    print(f"点击第 {next_page_num} 页成功")
                    time.sleep(3)
                    return True
            except:
                print(f"找不到第 {next_page_num} 页按钮")
            
            # 备用方案：尝试找下一页按钮
            next_selectors = [
                ".next", 
                ".next-page", 
                "a[class*='next']",
                "//a[contains(text(),'下一页')]",
                "//a[contains(text(),'>')]"
            ]
            
            for selector in next_selectors:
                try:
                    if selector.startswith("//"):
                        next_button = self.driver.find_element(By.XPATH, selector)
                    else:
                        next_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    
                    if next_button.is_enabled() and next_button.is_displayed():
                        self.driver.execute_script("arguments[0].click();", next_button)
                        print("点击下一页按钮成功")
                        time.sleep(3)
                        return True
                except:
                    continue
            
            print("找不到可用的翻页按钮")
            return False
            
        except Exception as e:
            print(f"翻页时出错: {e}")
            return False

    def close(self):
        """关闭浏览器"""
        self.driver.quit()

# 使用示例
if __name__ == "__main__":
    crawler = EastMoneyCrawler()
    try:
        print("开始爬取东方财富宁德时代新闻...")
        news_data = crawler.crawl_news("宁德时代", months=3, max_news=100)
        
        print(f"\n爬取完成！过滤后获取 {len(news_data)} 条新闻")
        
        if news_data:
            # 保存到CSV
            df = pd.DataFrame(news_data)
            filename = f"宁德时代_新闻_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"数据已保存到: {filename}")
            
            # 显示前几条数据
            print("\n最新3条新闻预览:")
            for i, news in enumerate(news_data[:3]):
                print(f"{i+1}. [{news['publish_time']}] {news['title']}")
                print(f"   正文预览: {news['content'][:100]}...")
                print()
                
        else:
            print("没有获取到有效的新闻数据")
        
    except Exception as e:
        print(f"爬取过程中出错: {e}")
    finally:
        crawler.close()
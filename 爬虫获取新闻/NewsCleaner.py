import pandas as pd
import re
import os

def clean_news_csv(file_path, output_path):
    """
    宁德时代新闻数据清洗工具
    """
    try:
        # 检查文件是否存在
        if not os.path.exists(file_path):
            print(f"错误：文件不存在 - {file_path}")
            return None
        
        # 读取CSV文件
        df = pd.read_csv(file_path, encoding='utf-8')
        print(f"原始数据量: {len(df)} 条")
        
        # 1. 去除完全重复的行
        df_cleaned = df.drop_duplicates()
        print(f"去除完全重复行后: {len(df_cleaned)} 条")
        
        # 2. 去除标题和链接都重复的行（保留第一条）
        df_cleaned = df_cleaned.drop_duplicates(subset=['title', 'link'], keep='first')
        print(f"去除标题链接重复后: {len(df_cleaned)} 条")
        
        # 3. 去除内容完全相同的行（即使时间不同）
        df_cleaned = df_cleaned.drop_duplicates(subset=['content'], keep='first')
        print(f"去除内容重复后: {len(df_cleaned)} 条")
        df_cleaned = df_cleaned.drop(['link', 'publish_time', 'crawl_time'], axis=1)

        # 4. 清洗标题
        def clean_title(title):
            if pd.isna(title):
                return title
            # 去除特殊字符和多余空格
            title = re.sub(r'[^\w\s\u4e00-\u9fff|！？，。；：""''（）《》【】]', '', str(title))
            title = re.sub(r'\s+', ' ', title).strip()
            return title
        
        df_cleaned['title'] = df_cleaned['title'].apply(clean_title)
        
        # 5. 清洗新闻内容 - 去除时间信息和广告文本
        def clean_content(content):
            if pd.isna(content):
                return ""
            
            content = str(content)
            
            # 去除时间信息 (格式: 2025-10-16 15:26:38)
            content = re.sub(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}', '', content)
            
            # 去除广告推广文本
            ads_patterns = [
                r'在东方财富看资讯行情.*?>>',
                r'炒股第一步，先开个股票账户',
                r'专业金融数据，下一代智能终端',
                r'全新妙想投研助理，立即体验',
                r'想炒股，先开户.*?APP搞定>>',
                r'免责声明.*?风险自担',
                r'数据来源.*?',
                r'图片来源.*?',
                r'（数据宝）',
                r'立即体验',
                r'证券日报网讯，',
                r'人民财讯\d+月\d+日电，',
                r'南方财经\d+月\d+日电，',
                r'上证报中国证券网讯',
                r'每经AI快讯，',
                r'北京商报讯',
                r'中新网.*?电',
                r'新京报贝壳财经讯，',
                r'进一步统计.*?',
                r'两融数据显示.*?',
                r'资金面上看.*?',
                r'拉长时间看.*?',
                r'消息面上.*?',
                r'点评：.*?',
                r'有分析认为.*?',
                r'据了解.*?',
                r'据悉.*?',
                r'公开资料显示.*?',
                r'天眼查.*?显示',
                r'企查查.*?显示'
            ]
            
            for pattern in ads_patterns:
                content = re.sub(pattern, '', content)
            # 去除多余的空格和换行
            content = re.sub(r'\s+', ' ', content)
            content = re.sub(r'\n+', '\n', content)
            
            # 去除首尾空白
            content = content.strip()
            
            return content
        
        df_cleaned['content'] = df_cleaned['content'].apply(clean_content)
        
        # 6. 过滤空内容或过短内容
        df_cleaned = df_cleaned[df_cleaned['content'].str.len() > 50]
        print(f"过滤短内容后: {len(df_cleaned)} 条")
        
        # 7. 保存清洗后的数据
        df_cleaned.to_csv(output_path, index=False, encoding='utf-8-sig')
        
        print(f"数据清洗完成！清洗后数据量: {len(df_cleaned)} 条")
        print(f"清洗后文件保存至: {output_path}")
        
        # 输出清洗统计信息
        print("\n=== 清洗统计信息 ===")
        print(f"去重统计:")
        print(f"  - 完全重复: {len(df) - len(df.drop_duplicates())} 条")
        print(f"  - 标题链接重复: {len(df.drop_duplicates()) - len(df.drop_duplicates(subset=['title', 'link']))} 条")
        print(f"  - 内容重复: {len(df.drop_duplicates(subset=['title', 'link'])) - len(df_cleaned) + (len(df) - len(df.drop_duplicates(subset=['title', 'link'])))} 条")
        print(f"  - 最终保留: {len(df_cleaned)} 条")
        
        return df_cleaned
        
    except Exception as e:
        print(f"清洗过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return None

# 使用示例
if __name__ == "__main__":
    input_file = r"C:\Users\Sonnet\Desktop\可盐可甜\爬虫\宁德时代_新闻_20251016_153125.csv"
    output_file = r"C:\Users\Sonnet\Desktop\可盐可甜\data_csv\宁德时代_新闻_清洗后.csv"

    cleaned_data = clean_news_csv(input_file, output_file)
    
    if cleaned_data is not None:
        print("\n=== 清洗后数据样例 ===")
        print(cleaned_data[['title']].head())
    else:
        print("清洗失败，请检查文件路径和格式")
import tushare as ts
import json
import pandas as pd
from datetime import datetime

def get_stock_data_and_save_json(ts_code, start_date, end_date, output_file=None):
    """
    参数:
    ts_code: 股票代码
    start_date: 开始日期，格式 'YYYYMMDD'
    end_date: 结束日期，格式 'YYYYMMDD'
    output_file: 输出文件名
    """

    # 设置Token ca9d388d9250c2aa920438f0cde735e6d3ed0430c8b31a1ef87018bb
    ts.set_token('ca9d388d9250c2aa920438f0cde735e6d3ed0430c8b31a1ef87018bb')
    pro = ts.pro_api()

    if output_file is None:
        output_file = f"stock_{ts_code.replace('.', '_')}_{start_date}_{end_date}.json"

    try:
        # 获取日线数据
        df = pro.daily(ts_code=ts_code, start_date=start_date, end_date=end_date)

        if df.empty:
            print("未获取到数据，请检查参数")
            return None

        # 数据清洗和格式化
        df = df.sort_values('trade_date')

        # 转换日期格式
        df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y-%m-%d')

        # 转换数据类型（确保数值类型正确）
        numeric_columns = ['open', 'high', 'low', 'close', 'pre_close', 'change', 'pct_chg', 'vol', 'amount']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # 转换为结构化数据
        structured_data = {
            'metadata': {
                'stock_code': ts_code,
                'start_date': start_date,
                'end_date': end_date,
                'data_count': len(df),
                'export_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            },
            'data': df.to_dict('records')
        }

        # 保存为JSON文件
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(structured_data, f, ensure_ascii=False, indent=2)

        print(f"数据已成功保存到 {output_file}")
        print(f"股票代码: {ts_code}")
        print(f"时间范围: {start_date} 到 {end_date}")
        print(f"数据条数: {len(df)}")

        return structured_data

    except Exception as e:
        print(f"获取数据时出错: {e}")
        return None


if __name__ == "__main__":
    data = get_stock_data_and_save_json(
        ts_code='300750.SZ',
        start_date='20250101',
        end_date='20250331'
    )
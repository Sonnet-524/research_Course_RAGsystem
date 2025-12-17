import tushare as ts
import pandas as pd

ts.set_token('ca9d388d9250c2aa920438f0cde735e6d3ed0430c8b31a1ef87018bb')
pro = ts.pro_api()

def get_complete_financial_data_and_save_csv(ts_code, period='20231231', output_file=None):
    """
    获取财务数据，将其转换为描述性文本，并保存为CSV文件。
    """
    if output_file is None:
        output_file = f'data_csv/report_{ts_code.replace(".", "_")}_{period}.csv'

    try:
        # 获取利润表数据
        income = pro.income(ts_code=ts_code, period=period).iloc[0]
        # 获取资产负债表数据
        balance = pro.balancesheet(ts_code=ts_code, period=period).iloc[0]
        # 获取现金流量表数据
        cashflow = pro.cashflow(ts_code=ts_code, period=period).iloc[0]
        # 获取财务指标
        fina_indicator = pro.fina_indicator(ts_code=ts_code, period=period).iloc[0]

        # --- 将结构化数据“翻译”成自然语言句子 ---
        report_summary_text = (
            f"在{period}报告期内，公司{ts_code}的财务表现摘要如下："
            f"利润方面，营业总收入为{income['total_revenue']/1e8:.2f}亿元，归属于母公司的净利润为{income['n_income_attr_p']/1e8:.2f}亿元。"
            f"资产负-债方面，公司总资产为{balance['total_assets']/1e8:.2f}亿元，总负债为{balance['total_liab']/1e8:.2f}亿元，资产负债率为{fina_indicator['debt_to_assets']:.2f}%。"
            f"现金流量方面，经营活动产生的现金流量净额为{cashflow['n_cashflow_act']/1e8:.2f}亿元。"
            f"关键财务指标显示，净资产收益率(ROE)为{fina_indicator['roe']:.2f}%，基本每股收益(EPS)为{fina_indicator['eps']:.2f}元。"
        )

        # 创建一个DataFrame，列名可以简单点，因为内容最重要
        df_to_save = pd.DataFrame([{'content': report_summary_text}])

        # 确保目录存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # 保存为CSV文件，不带索引和表头
        df_to_save.to_csv(output_file, index=False, header=True, encoding='utf-8-sig')

        print(f"财报摘要已成功转换为文本并保存到: {output_file}")

    except Exception as e:
        print(f"处理财报数据时出错: {e}")

if __name__ == "__main__":
    import os
    # 假设 period 是 20231231
    get_complete_financial_data_and_save_csv('300750.SZ', period='20231231')

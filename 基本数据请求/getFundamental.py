import tushare as ts
import pandas as pd

ts.set_token('ca9d388d9250c2aa920438f0cde735e6d3ed0430c8b31a1ef87018bb')
pro = ts.pro_api()

def get_company_info_and_save_csv(ts_code, period='20231231', output_file=None):
    """
    获取公司基本面信息，转换为描述性文本，并保存为CSV。
    """
    if output_file is None:
        output_file = f'data_csv/fundamental_{ts_code.replace(".", "_")}.csv'
        
    try:
        # 获取公司基本资料
        df_company = pro.stock_company(ts_code=ts_code).iloc[0]
        # 获取财务指标数据
        df_fina = pro.fina_indicator(ts_code=ts_code, period=period).iloc[0]
        
        #将数据翻译成自然语言
        fundamental_summary_text = (
            f"公司{df_company['com_name']}（股票代码：{ts_code}）是一家注册在{df_company['province']}的上市公司，"
            f"经营范围为{df_company['business_scope']}，其主营业务包括{df_company['main_business']}。"
            f"公司的法人代表是{df_company['chairman']}。"
            f"根据最新数据，公司的关键财务指标表现为：净资产收益率(ROE)为{df_fina['roe']:.2f}%，"
            f"净利润同比增长率为{df_fina['netprofit_yoy']:.2f}%，销售毛利率为{df_fina['grossprofit_margin']:.2f}%，"
            f"资产负债率为{df_fina['debt_to_assets']:.2f}%。"
        )

        df_to_save = pd.DataFrame([{'content': fundamental_summary_text}])

        # 确保目录存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        df_to_save.to_csv(output_file, index=False, header=True, encoding='utf-8-sig')

        print(f"公司基本面信息已成功转换为文本并保存到: {output_file}")

    except Exception as e:
        print(f"处理基本面数据时出错: {e}")

if __name__ == "__main__":
    import os
    get_company_info_and_save_csv('300750.SZ')
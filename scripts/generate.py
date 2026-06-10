#!/usr/bin/env python3
"""
報表自動化專案 - 營收圖表生成與 AI 分析
"""

import sys
import os
import base64
import importlib.util
import matplotlib.pyplot as plt
from io import BytesIO
from dotenv import load_dotenv
from openai import OpenAI

# 載入 .env
load_dotenv(os.path.join(os.path.dirname(__file__), '../.env'))
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 優先設定中文字體
plt.rcParams['font.sans-serif'] = ['Hiragino Sans GB', 'Songti SC', 'Heiti SC', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

spec = importlib.util.spec_from_file_location(
    "ChartSkill", 
    "/Users/chihchunchen/Desktop/AI_homework_2/examples/01_basic_chart_skill.py"
)
chart_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chart_module)
ChartSkill = chart_module.ChartSkill


def generate_line_chart():
    """生成營收折線圖"""
    skill = ChartSkill()
    
    plt.rcParams['font.sans-serif'] = ['Hiragino Sans GB', 'Songti SC', 'Heiti SC', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False

    data = [
        {"period": "1月", "revenue": 120000},
        {"period": "2月", "revenue": 150000},
        {"period": "3月", "revenue": 180000},
        {"period": "4月", "revenue": 165000},
        {"period": "5月", "revenue": 210000},
        {"period": "6月", "revenue": 195000},
        {"period": "7月", "revenue": 230000},
        {"period": "8月", "revenue": 260000},
        {"period": "9月", "revenue": 245000},
        {"period": "10月", "revenue": 280000},
        {"period": "11月", "revenue": 310000},
        {"period": "12月", "revenue": 350000}
    ]

    result = skill.generate({
        "chartType": "line",
        "data": data,
        "xField": "period",
        "yField": "revenue",
        "title": "2024年度營收趨勢",
        "options": {"format": "png", "dpi": 150}
    })

    return result, data


def generate_pie_chart():
    """生成營收占比圓餅圖"""
    plt.rcParams['font.sans-serif'] = ['Hiragino Sans GB', 'Songti SC', 'Heiti SC', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False

    data = [
        {"product": "產品A", "revenue": 500000},
        {"product": "產品B", "revenue": 300000},
        {"product": "產品C", "revenue": 200000},
        {"product": "產品D", "revenue": 150000},
        {"product": "產品E", "revenue": 100000}
    ]

    fig, ax = plt.subplots(figsize=(8, 6))
    
    categories = [d["product"] for d in data]
    values = [d["revenue"] for d in data]
    colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6"]
    
    wedges, texts, autotexts = ax.pie(
        values, 
        labels=categories,
        autopct='%1.1f%%',
        colors=colors[:len(values)],
        startangle=90
    )
    
    ax.set_title("2024年度產品營收占比")
    
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=150, bbox_inches='tight')
    buffer.seek(0)
    
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close(fig)
    
    return {
        "success": True,
        "imageBase64": f"data:image/png;base64,{img_base64}",
        "metadata": {"format": "png", "dpi": 150}
    }, data


def analyze_revenue(data, chart_type):
    """使用 AI 分析營收數據"""
    if chart_type == "line":
        text_data = "\n".join([f"{d['period']} 營收: ${d['revenue']:,}" for d in data])
        prompt = f"""
        請扮演專業財務分析師。以下為 2024 年度月度營收數據：
        {text_data}

        請簡短分析趨勢，並給出 3 個重點摘要（條列式）。
        """
    else:
        text_data = "\n".join([f"{d['product']}: ${d['revenue']:,}" for d in data])
        prompt = f"""
        請扮演專業財務分析師。以下為 2024 年度各產品營收占比數據：
        {text_data}

        請簡短分析產品表現，並給出 3 個重點建議（條列式）。
        """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "你是一個專業的財務分析師。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=800
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"AI 分析失敗: {e}"


def main():
    import argparse
    parser = argparse.ArgumentParser(description="報表自動化專案")
    parser.add_argument("--type", choices=["line", "pie"], default="line", help="圖表類型")
    parser.add_argument("--analyze", action="store_true", help="是否包含 AI 分析")
    args = parser.parse_args()

    base_dir = "/Users/chihchunchen/Desktop/報表自動化專案"

    if args.type == "line":
        result, data = generate_line_chart()
        filename = os.path.join(base_dir, "images/demo1.png")
    else:
        result, data = generate_pie_chart()
        filename = os.path.join(base_dir, "images/demo2.png")

    if result["success"]:
        img_data = base64.b64decode(result["imageBase64"].split(",")[1])
        with open(filename, "wb") as f:
            f.write(img_data)
        print(f"✓ {args.type} 圖表已保存至: {filename}")
        
        if args.analyze:
            print("\n🤖 AI 分析結果：")
            analysis = analyze_revenue(data, args.type)
            print(analysis)
            
            # 保存分析報告
            report_path = os.path.join(base_dir, "reports", f"{args.type}_analysis.txt")
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(analysis)
            print(f"\n✓ 分析報告已保存至: {report_path}")
    else:
        print(f"✗ 生成失敗: {result.get('error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
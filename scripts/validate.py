#!/usr/bin/env python3
"""
營收圖表驗證腳本

使用 JSON Schema 驗證輸入資料
"""

import jsonschema
from typing import Dict, Any, Tuple

REVENUE_CHART_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "chartType": {
            "type": "string",
            "enum": ["line", "pie"]
        },
        "data": {
            "type": "array",
            "minItems": 1,
            "items": {"type": "object"}
        },
        "xField": {"type": "string"},
        "yField": {"type": "string"},
        "categoryField": {"type": "string"},
        "valueField": {"type": "string"},
        "title": {"type": "string"},
        "options": {"type": "object"}
    },
    "required": ["chartType", "data"]
}


class RevenueChartValidator:
    """營收圖表驗證器"""

    def validate(self, input_data: Dict[str, Any]) -> Tuple[bool, str]:
        """驗證輸入資料

        Returns:
            (is_valid, error_message)
        """
        try:
            jsonschema.validate(input_data, REVENUE_CHART_SCHEMA)

            # 業務邏輯驗證
            error = self._validate_business_logic(input_data)
            if error:
                return False, error

            return True, ""

        except jsonschema.ValidationError as e:
            return False, f"格式錯誤: {e.message}"

    def _validate_business_logic(self, data: Dict) -> str:
        """業務邏輯驗證"""
        chart_type = data.get("chartType")
        
        if chart_type == "line":
            if "xField" not in data or "yField" not in data:
                return "line 圖表需要 xField 和 yField"
            
            sample = data["data"][0]
            if data["xField"] not in sample:
                return f"缺少 X 軸欄位: {data['xField']}"
            if data["yField"] not in sample:
                return f"缺少 Y 軸欄位: {data['yField']}"

            for i, item in enumerate(data["data"]):
                val = item.get(data["yField"])
                if not isinstance(val, (int, float)):
                    return f"第 {i+1} 筆資料的 Y 值不是數字: {val}"
        
        elif chart_type == "pie":
            if "categoryField" not in data or "valueField" not in data:
                return "pie 圖表需要 categoryField 和 valueField"
            
            sample = data["data"][0]
            if data["categoryField"] not in sample:
                return f"缺少 categoryField: {data['categoryField']}"
            if data["valueField"] not in sample:
                return f"缺少 valueField: {data['valueField']}"

            for i, item in enumerate(data["data"]):
                val = item.get(data["valueField"])
                if not isinstance(val, (int, float)):
                    return f"第 {i+1} 筆資料的 value 不是數字: {val}"

        return ""


if __name__ == "__main__":
    # 測試 line
    test_data_line = {
        "chartType": "line",
        "data": [
            {"period": "1月", "revenue": 120000},
            {"period": "2月", "revenue": 150000}
        ],
        "xField": "period",
        "yField": "revenue",
        "title": "月度營收"
    }
    
    # 測試 pie
    test_data_pie = {
        "chartType": "pie",
        "data": [
            {"product": "產品A", "revenue": 500000},
            {"product": "產品B", "revenue": 300000},
            {"product": "產品C", "revenue": 200000}
        ],
        "categoryField": "product",
        "valueField": "revenue",
        "title": "產品營收占比"
    }

    validator = RevenueChartValidator()
    
    is_valid, error = validator.validate(test_data_line)
    print(f"line 驗證: {'✓ 通過' if is_valid else f'✗ 失敗 ({error})'}")
    
    is_valid, error = validator.validate(test_data_pie)
    print(f"pie 驗證: {'✓ 通過' if is_valid else f'✗ 失敗 ({error})'}")
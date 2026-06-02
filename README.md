# 使用说明

## 代码作用

`src/bond_fetcher.py`

- 从中国货币网英文债券信息接口获取数据。
- 查询条件为 `Bond Type = Treasury Bond`、`Issue Year = 2023`。
- 提取字段：`ISIN`、`Bond Code`、`Issuer`、`Bond Type`、`Issue Date`、`Latest Rating`。
- 将结果保存为 CSV 文件：`output/treasury_bond_2023.csv`。

`src/reg_search.py`

- 提供 `reg_search(text, regex_list)` 方法。
- 根据用户传入的正则表达式，从文本中提取对应字段。
- 支持一个字段匹配单个结果或多个结果。
- 中文日期会自动转换为 `YYYY-MM-DD` 格式。

## 使用流程

### 1. 抓取债券数据

在项目根目录执行：

```powershell
python src\bond_fetcher.py
```

执行后会生成或更新：

```text
output/treasury_bond_2023.csv
```

### 2. 使用正则匹配函数

示例：

```python
from src.reg_search import reg_search

text = """
股票代码：600900.SH
换股期限：2023 年 6 月 2 日至 2027 年 6 月 1 日止。
"""

regex_list = [{
    "标的证券": r"股票代码：(\d{6}\.(?:SH|SZ|BJ))",
    "换股期限": r"(\d{4}\s*年\s*\d{1,2}\s*月\s*\d{1,2}\s*日)",
}]

result = reg_search(text, regex_list)
print(result)
```

输出：

```python
[{"标的证券": "600900.SH", "换股期限": ["2023-06-02", "2027-06-01"]}]
```

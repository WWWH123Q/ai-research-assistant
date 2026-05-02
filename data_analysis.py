import pandas as pd
import requests

def read_table(uploaded_file):
    """
    读取 CSV 或 Excel 文件。
    """
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        return pd.read_csv(uploaded_file)

    if file_name.endswith(".xlsx") or file_name.endswith(".xls"):
        return pd.read_excel(uploaded_file)

    raise ValueError("只支持 CSV、XLSX、XLS 文件")


def basic_table_summary(df: pd.DataFrame):
    """
    生成基础表格统计信息。
    """
    summary = {
        "shape": df.shape,
        "columns": list(df.columns),
        "missing_values": df.isnull().sum(),
        "describe": df.describe(include="all")
    }

    return summary


def find_metric_columns(df: pd.DataFrame):
    """
    自动识别常见实验指标列。
    """
    metric_keywords = [
        "csi", "hss", "ssim", "rmse", "mae", "mse", "pod", "far"
    ]

    metric_cols = []

    for col in df.columns:
        col_lower = str(col).lower()
        for keyword in metric_keywords:
            if keyword in col_lower:
                metric_cols.append(col)
                break

    return metric_cols


def find_model_column(df: pd.DataFrame):
    """
    自动识别模型名称列。
    """
    possible_names = ["model", "method", "模型", "方法", "name"]

    for col in df.columns:
        col_lower = str(col).lower()
        if col_lower in possible_names:
            return col

    return df.columns[0]


def analyze_best_metrics(df: pd.DataFrame):
    """
    自动找出每个指标上的最佳模型。
    对 CSI / HSS / SSIM / POD 等指标取最大值；
    对 RMSE / MAE / MSE / FAR 等指标取最小值。
    """
    model_col = find_model_column(df)
    metric_cols = find_metric_columns(df)

    results = []

    for col in metric_cols:
        if not pd.api.types.is_numeric_dtype(df[col]):
            continue

        col_lower = str(col).lower()

        if any(x in col_lower for x in ["rmse", "mae", "mse", "far", "loss"]):
            best_idx = df[col].idxmin()
            direction = "越低越好"
        else:
            best_idx = df[col].idxmax()
            direction = "越高越好"

        results.append({
            "指标": col,
            "评价方向": direction,
            "最佳模型": df.loc[best_idx, model_col],
            "最佳数值": df.loc[best_idx, col]
        })

    return pd.DataFrame(results)


def overall_best_model(best_df: pd.DataFrame):
    """
    根据各指标最佳次数，粗略判断综合表现最好的模型。
    """
    if best_df.empty:
        return None

    counts = best_df["最佳模型"].value_counts()
    best_model = counts.index[0]
    best_count = counts.iloc[0]

    return best_model, best_count, counts
def generate_experiment_report(df: pd.DataFrame, best_df: pd.DataFrame, overall_result):
    """
    调用本地 Ollama 模型，根据实验表格和统计结果生成 SCI 风格实验分析。
    """
    table_text = df.to_string(index=False)

    if best_df.empty:
        best_text = "No metric-specific best results were identified."
    else:
        best_text = best_df.to_string(index=False)

    if overall_result is not None:
        best_model, best_count, counts = overall_result
        overall_text = (
            f"The overall best model is {best_model}, "
            f"which achieves the best performance on {best_count} metrics.\n"
            f"Best-count statistics:\n{counts.to_string()}"
        )
    else:
        overall_text = "No overall best model was identified."

    prompt = f"""
You are an academic writing assistant for SCI journal papers.

The following table shows quantitative comparison results for precipitation nowcasting models.

[Original Experimental Table]
{table_text}

[Best Results by Metric]
{best_text}

[Overall Summary]
{overall_text}

Please write one SCI-style experimental analysis paragraph in English.

Requirements:
1. Focus on the best-performing model and its advantages.
2. Mention CSI, HSS, SSIM, and RMSE if they appear in the table.
3. Explain the performance trend objectively.
4. Avoid exaggeration.
5. Do not invent numbers that are not in the table.
6. The paragraph should be suitable for the Results and Discussion section.
7. Keep it within 180–250 words.
"""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5:3b",
                "prompt": prompt,
                "stream": False
            },
            timeout=180
        )

        response.raise_for_status()
        data = response.json()

        return data.get("response", "模型没有返回有效分析。")

    except requests.exceptions.ConnectionError:
        return (
            "无法连接 Ollama。本地模型服务可能没有启动。\n\n"
            "请先确认 Ollama 正在运行，或者在终端测试：\n"
            '& "$env:LOCALAPPDATA\\Programs\\Ollama\\ollama.exe" run qwen2.5:3b'
        )

    except requests.exceptions.Timeout:
        return (
            "本地模型响应超时。可以尝试减少表格行数，或者换用更小的输入。"
        )

    except Exception as e:
        return f"生成实验分析失败：{e}"
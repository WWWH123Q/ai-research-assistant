import re
import requests
import pdfplumber
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def clean_text(text: str) -> str:
    """
    对 PDF 提取出的文本做基础清洗。
    """
    text = text.replace("-\n", "")
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_text_from_pdf(uploaded_file) -> str:
    """
    从 Streamlit 上传的 PDF 文件中提取正文。
    """
    full_text = ""

    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                full_text += page_text + "\n"

    return clean_text(full_text)


def split_text_into_chunks(text: str, chunk_size: int = 800, overlap: int = 100):
    """
    把长文本切成多个文本片段。
    """
    chunks = []

    if not text:
        return chunks

    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks


def retrieve_relevant_chunks(question: str, chunks, top_k: int = 3, min_score: float = 0.01):
    """
    使用 TF-IDF 从 PDF chunks 中检索与问题最相关的片段。
    使用字符 n-gram，对 PDF 缺少空格的情况更鲁棒。
    """
    if not question.strip():
        return []

    if not chunks:
        return []

    vectorizer = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(3, 5),
        lowercase=True,
        max_features=20000
    )

    all_texts = chunks + [question]
    tfidf_matrix = vectorizer.fit_transform(all_texts)

    chunk_vectors = tfidf_matrix[:-1]
    question_vector = tfidf_matrix[-1]

    similarities = cosine_similarity(question_vector, chunk_vectors).flatten()
    ranked_indices = similarities.argsort()[::-1]

    results = []

    for idx in ranked_indices:
        score = float(similarities[idx])

        if score < min_score:
            continue

        start = max(0, idx - 1)
        end = min(len(chunks), idx + 2)

        context = ""
        for chunk_id in range(start, end):
            context += f"\n\n[Chunk {chunk_id}]\n{chunks[chunk_id]}"

        results.append({
            "chunk_id": int(idx),
            "score": score,
            "text": chunks[idx],
            "context": context.strip()
        })

        if len(results) >= top_k:
            break

    return results


def answer_question_with_context(question: str, retrieval_results):
    """
    根据检索到的 PDF 相关段落，调用本地 Ollama 模型生成回答。
    不需要 OpenAI API Key。
    """
    if not retrieval_results:
        return "没有检索到相关段落，因此无法生成可靠回答。"

    context_text = "\n\n".join(
        item.get("context", item["text"]) for item in retrieval_results
    )

    prompt = f"""
你是一个严谨的科研论文阅读助手。

请只根据下面给定的 PDF 片段回答用户问题。
如果片段信息不足，请明确说明“当前检索到的 PDF 片段不足以回答”。

【PDF 相关片段】
{context_text}

【用户问题】
{question}

请用中文回答，要求：
1. 回答控制在 300 字以内；
2. 先用 1 句话给出直接答案；
3. 再用 2–4 个要点说明依据；
4. 如果涉及论文贡献，请重点概括“方法设计、实验验证、实际意义”；
5. 不要编造 PDF 片段中没有的信息；
6. 不要写“分步骤说明”这类过度模板化的小标题。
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

        return data.get("response", "模型没有返回有效回答。")

    except requests.exceptions.ConnectionError:
        return (
            "无法连接 Ollama。本地模型服务可能没有启动。\n\n"
            "请先确认 Ollama 正在运行，然后在终端测试：\n"
            '& "$env:LOCALAPPDATA\\Programs\\Ollama\\ollama.exe" run qwen2.5:3b'
        )

    except requests.exceptions.Timeout:
        return (
            "本地模型响应超时。可以尝试：\n"
            "1. 把返回相关段落数量调成 1 或 2；\n"
            "2. 重新提问；\n"
            "3. 换更短的 PDF 或减少 chunk 上下文。"
        )

    except Exception as e:
        return f"调用本地模型失败：{e}"
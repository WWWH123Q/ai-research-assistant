import streamlit as st

from rag import (
    extract_text_from_pdf,
    split_text_into_chunks,
    retrieve_relevant_chunks,
    answer_question_with_context
)

from data_analysis import (
    read_table,
    basic_table_summary,
    analyze_best_metrics,
    overall_best_model,
    generate_experiment_report
)


st.set_page_config(
    page_title="AI Research Assistant",
    layout="wide"
)

st.title("AI Research Assistant")
st.write("一个面向论文阅读与实验表格分析的 AI 小助手。")
if "pdf_answer" not in st.session_state:
    st.session_state["pdf_answer"] = ""

if "experiment_report" not in st.session_state:
    st.session_state["experiment_report"] = ""

tab1, tab2 = st.tabs(["PDF 文档问答", "实验表格分析"])


with tab1:
    st.header("PDF 文档读取与问答")

    uploaded_pdf = st.file_uploader(
        "上传一篇论文 PDF",
        type=["pdf"],
        key="pdf_uploader"
    )

    if uploaded_pdf is not None:
        with st.spinner("正在读取 PDF..."):
            text = extract_text_from_pdf(uploaded_pdf)
            chunks = split_text_into_chunks(text)

        st.success("PDF 读取成功！")

        st.subheader("基本信息")
        st.write(f"提取文本总长度：{len(text)} 个字符")
        st.write(f"切分后的文本片段数量：{len(chunks)} 个")

        with st.expander("查看前 1000 字预览"):
            st.write(text[:1000])

        with st.expander("查看前 3 个文本片段"):
            for i, chunk in enumerate(chunks[:3], start=1):
                st.markdown(f"### Chunk {i}")
                st.write(chunk)

        st.divider()

        st.subheader("根据问题检索相关段落并回答")

        question = st.text_input(
            "请输入你想问论文的问题",
            placeholder="例如：What is the main contribution of this paper?"
        )

        top_k = st.slider(
            "返回相关段落数量",
            min_value=1,
            max_value=5,
            value=1
        )

        if st.button("检索并生成回答"):
            if not question.strip():
                st.warning("请先输入问题。")
            else:
                results = retrieve_relevant_chunks(question, chunks, top_k=top_k)

                st.subheader("检索结果")

                if not results:
                    st.warning("没有检索到明显相关的段落。可以尝试换一种问法。")
                else:
                    for i, item in enumerate(results, start=1):
                        st.markdown(f"### 相关段落 {i}")
                        st.write(f"核心 Chunk ID: {item['chunk_id']}")
                        st.write(f"相似度分数: {item['score']:.4f}")

                        with st.expander("查看核心段落"):
                            st.write(item["text"])

                        with st.expander("查看上下文"):
                            st.write(item["context"])

                    st.divider()

                    st.subheader("AI 回答")

                    with st.spinner("正在基于相关段落生成回答..."):
                        answer = answer_question_with_context(question, results)

                    st.session_state["pdf_answer"] = answer

                    st.write(answer)

                    st.download_button(
                        label="下载 PDF 问答结果",
                        data=answer,
                        file_name="pdf_answer.md",
                        mime="text/markdown"
                    )


with tab2:
    st.header("实验表格自动分析")

    uploaded_table = st.file_uploader(
        "上传 CSV 或 Excel 实验表格",
        type=["csv", "xlsx", "xls"],
        key="table_uploader"
    )

    if uploaded_table is not None:
        with st.spinner("正在读取表格..."):
            df = read_table(uploaded_table)

        st.success("表格读取成功！")

        st.subheader("数据预览")
        st.dataframe(df)

        summary = basic_table_summary(df)

        st.subheader("基础信息")
        st.write(f"表格维度：{summary['shape'][0]} 行 × {summary['shape'][1]} 列")

        st.write("列名：")
        st.write(summary["columns"])

        st.subheader("缺失值统计")
        st.write(summary["missing_values"])

        st.subheader("描述性统计")
        st.dataframe(summary["describe"])

        st.divider()

        st.subheader("各指标最佳结果")

        best_df = analyze_best_metrics(df)

        if best_df.empty:
            st.warning("没有自动识别到 CSI、HSS、SSIM、RMSE 等常见指标列。请检查表头命名。")
        else:
            st.dataframe(best_df)

            overall = overall_best_model(best_df)

            if overall is not None:
                best_model, best_count, counts = overall

                st.subheader("综合表现初步判断")
                st.write(
                    f"根据各指标最佳次数统计，**{best_model}** 在 {best_count} 个指标上取得最佳结果，"
                    f"可以初步认为其综合表现较优。"
                )

                st.write("各模型最佳次数：")
                st.write(counts)
                st.divider()

                st.subheader("生成 SCI 风格实验分析")

                if st.button("生成实验分析段落"):
                    with st.spinner("正在生成 SCI 风格实验分析..."):
                        report = generate_experiment_report(df, best_df, overall)

                    st.session_state["experiment_report"] = report

                if st.session_state["experiment_report"]:
                    st.write(st.session_state["experiment_report"])

                    st.download_button(
                        label="下载实验分析段落",
                        data=st.session_state["experiment_report"],
                        file_name="experiment_analysis.md",
                        mime="text/markdown"
                    )
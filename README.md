# AI Research Assistant

<p align="center">
  <b>A lightweight AI assistant for research paper reading, RAG-based PDF Q&A, and experimental table analysis.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue" />
  <img src="https://img.shields.io/badge/Streamlit-App-red" />
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-black" />
  <img src="https://img.shields.io/badge/RAG-TF--IDF-green" />
  <img src="https://img.shields.io/badge/Status-Active-brightgreen" />
</p>

---

## 📖 Introduction

**AI Research Assistant** is a lightweight research-oriented AI tool designed for academic paper reading, PDF question answering, experimental table analysis, and SCI-style experimental report generation.

The project provides two practical workflows:

```text
PDF Paper → Text Extraction → Chunking → Retrieval → Local LLM Answer
```

```text
Experiment Table → Statistical Analysis → Best Metric Detection → SCI-style Report Generation
```

Unlike many cloud-based AI tools, this project supports **local large language models through Ollama**, allowing users to perform PDF-based question answering and report generation without relying on paid API quotas.

This project is especially suitable for:

- Academic paper reading
- Research paper question answering
- Experimental result table analysis
- Model comparison result summarization
- SCI-style Results and Discussion writing assistance
- AI + data analysis portfolio demonstration

---

## ✨ Highlights

- 📄 **PDF Paper Q&A**  
  Upload a research paper PDF and ask questions based on its content.

- 🔍 **Lightweight RAG Pipeline**  
  Uses PDF text extraction, chunk splitting, and TF-IDF retrieval to find relevant passages.

- 🤖 **Local LLM Support**  
  Uses Ollama and Qwen2.5 for local answer generation without paid API access.

- 📊 **Experimental Table Analysis**  
  Upload CSV or Excel files and automatically analyze model performance metrics.

- 🧪 **SCI-style Report Generation**  
  Generate English experimental analysis paragraphs for scientific writing.

- 💾 **Downloadable Outputs**  
  Download PDF Q&A results and generated experiment analysis reports.

- 🧩 **Easy to Extend**  
  The project can be extended with embedding retrieval, vector databases, chart visualization, and multi-model support.

---

## 🖼️ Interface Preview

### 📄 PDF Paper Reading and Question Answering

The PDF Q&A module supports PDF upload, text extraction, relevant passage retrieval, and local LLM-based answer generation.

![PDF Paper Reading and Question Answering](assets/1.png)

---

### 📊 Experimental Table Analysis

The experimental table analysis module supports CSV / Excel upload, automatic metric recognition, best-model detection, and descriptive statistics.

![Experimental Table Analysis](assets/2.png)

---

### 🧪 SCI-style Experimental Description Generation

Based on the uploaded experimental table and metric statistics, the system can generate an SCI-style analysis paragraph for the Results and Discussion section.

![SCI-style Experimental Description Generation](assets/3.png)

---

## 🧩 Main Functions

### 1. PDF Paper Question Answering

The PDF module supports:

- PDF upload
- Text extraction with `pdfplumber`
- Text cleaning
- Chunk splitting
- TF-IDF-based relevant passage retrieval
- Local LLM answer generation
- Markdown answer download

Example question:

```text
What is the main contribution of this paper?
```

---

### 2. Experimental Table Analysis

The table analysis module supports:

- CSV / Excel upload
- Data preview
- Table shape and column inspection
- Missing value statistics
- Descriptive statistics
- Automatic metric recognition
- Best model detection

Supported metric examples:

```text
CSI, HSS, SSIM, RMSE, MAE, MSE, POD, FAR
```

Default metric direction:

| Metric Type | Direction |
|---|---|
| CSI / HSS / SSIM / POD | Higher is better |
| RMSE / MAE / MSE / FAR | Lower is better |

---

### 3. SCI-style Experimental Report Generation

Based on the uploaded experimental table and automatically detected best results, the system can generate an English analysis paragraph suitable for the **Results and Discussion** section of a scientific paper.

The generated report can be downloaded as a Markdown file.

---

## 📂 Project Structure

```text
ai_assistant/
├── app.py                 # Streamlit main application
├── rag.py                 # PDF reading, chunking, retrieval, and local LLM Q&A
├── data_analysis.py       # Table analysis and experiment report generation
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation
├── .gitignore             # Git ignored files
├── assets/                # Interface screenshots
│   ├── 1.png
│   ├── 2.png
│   └── 3.png
└── data/                  # Local data folder, not uploaded to GitHub
```

---

## 🛠️ Environment Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/ai-research-assistant.git
cd ai-research-assistant
```

If you are running the project locally before uploading it to GitHub, directly enter the local project folder:

```bash
cd ai_assistant
```

---

### 2. Create a Python Environment

Using `venv`:

```bash
python -m venv .venv
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

Or use an existing Conda environment:

```bash
conda activate your_env_name
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

If the network is slow, use a mirror:

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
```

---

## 🤖 Ollama Local Model Setup

This project uses **Ollama** to run a local large language model.

### 1. Install Ollama

Download and install Ollama for Windows.

After installation, check whether Ollama is available:

```bash
ollama --version
```

If the command is not recognized on Windows, use the full path:

```powershell
& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" --version
```

---

### 2. Download Qwen2.5

Recommended lightweight model:

```bash
ollama pull qwen2.5:3b
```

If your computer has better performance, you can use:

```bash
ollama pull qwen2.5:7b
```

---

### 3. Test the Model

```bash
ollama run qwen2.5:3b
```

Then input:

```text
你好，请用一句话介绍你自己。
```

If the model responds normally, the local LLM is ready.

---

## 🚀 Run the Application

In the project root directory, run:

```bash
streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

---

## 📄 PDF Q&A Workflow

1. Open the **PDF 文档问答** tab.
2. Upload a PDF paper.
3. Enter a question.
4. Select the number of retrieved passages.
5. Click **检索并生成回答**.
6. View retrieved chunks and the AI-generated answer.
7. Download the answer as a Markdown file.

---

## 📊 Experimental Table Analysis Workflow

1. Open the **实验表格分析** tab.
2. Upload a CSV or Excel file.
3. View the table preview and basic statistics.
4. Check the best model under each metric.
5. Generate an SCI-style experimental analysis paragraph.
6. Download the generated report.

---

## 📌 Recommended Table Format

For best results, use a single-row header.

Example:

```text
Model, CSI-0.1, CSI-0.3, CSI-0.5, CSI-0.7, CSI-0.8, HSS-0.1, HSS-0.3, HSS-0.5, HSS-0.7, HSS-0.8, SSIM, RMSE
```

Example table:

| Model | CSI-0.1 | CSI-0.3 | CSI-0.5 | HSS-0.1 | HSS-0.3 | SSIM | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| ConvLSTM | 0.70 | 0.55 | 0.40 | 0.50 | 0.41 | 0.82 | 0.120 |
| TrajGRU | 0.72 | 0.58 | 0.43 | 0.53 | 0.44 | 0.84 | 0.115 |
| Ours | 0.78 | 0.65 | 0.51 | 0.60 | 0.52 | 0.88 | 0.090 |

---

## 🧠 Method Overview

### PDF Q&A

```text
PDF Upload
    ↓
Text Extraction
    ↓
Text Cleaning
    ↓
Chunk Splitting
    ↓
TF-IDF Retrieval
    ↓
Local LLM Answer Generation
```

### Table Analysis

```text
CSV / Excel Upload
    ↓
pandas DataFrame
    ↓
Metric Detection
    ↓
Best Model Analysis
    ↓
SCI-style Report Generation
```

---

## 🔧 Key Dependencies

| Library | Function |
|---|---|
| Streamlit | Web interface |
| pdfplumber | PDF text extraction |
| pandas | Table reading and analysis |
| openpyxl | Excel file support |
| scikit-learn | TF-IDF retrieval |
| requests | Ollama API call |
| Ollama | Local LLM backend |
| Qwen2.5 | Local language model |

---

## 🧪 Example Use Cases

- Academic paper reading assistant
- Research paper Q&A system
- Experimental result table analyzer
- SCI writing assistant for Results and Discussion
- Lightweight RAG demo project
- AI + data analysis portfolio project

---

## 🛣️ Roadmap

- [ ] Replace TF-IDF retrieval with embedding-based retrieval.
- [ ] Add Chroma vector database.
- [ ] Support multiple PDF files.
- [ ] Add PDF table extraction.
- [ ] Add chart visualization for experiment tables.
- [ ] Add model selection in the Streamlit sidebar.
- [ ] Support OpenAI, Gemini, and Ollama switching.
- [ ] Add Chinese and English report generation modes.
- [ ] Add automatic Related Work summary generation.
- [ ] Add export to Word or PDF.

---

## ⚠️ Notes

This project is designed for research assistance.  
Generated content should be manually checked before being used in academic writing, especially for experimental conclusions, numerical comparisons, and paper submissions.

---

## 📜 License

This project is released under the MIT License.

---

## 🙋 Acknowledgements

This project uses open-source tools including Streamlit, pandas, pdfplumber, scikit-learn, Ollama, and Qwen.
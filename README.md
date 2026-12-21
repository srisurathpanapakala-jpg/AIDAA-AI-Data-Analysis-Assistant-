# AIDAA — AI Data Analysis Assistant

**Local AI for accessible data analysis.**

AIDAA is a Python and Streamlit project I built to help people explore spreadsheets without needing to know programming or complex analytics tools. It uses DeepSeek-Coder through Ollama to turn natural-language questions into Python/Pandas analysis, and brings data exploration, forecasting, insights and PDF reporting into one interface.

**Developer:** Sri Surath Panapakala · M.Sc. Data Science, 2026

![AIDAA dashboard with a sales dataset](screenshots/dashboard.png)

## Why I built it

A small business owner may have thousands of sales records but only want to answer a simple question: which products or regions are doing well? I wanted to make that kind of analysis more accessible.

I also wanted to avoid sending uploaded spreadsheets to cloud-based AI services. AIDAA connects to a locally running Ollama model. Once the model and dependencies have been downloaded, the intended workflow runs locally without an external LLM API.

## What the application does

| Feature | Description |
| --- | --- |
| Dashboard | Upload CSV or Excel, profile columns, inspect data quality and view summary statistics. |
| Data Explorer | Preview the dataset, inspect column information and explore visualizations. |
| AI Copilot | Ask questions in plain English; generate Python/Pandas calculations or chart requests using the dataset's schema. |
| Forecast Studio | Select a date and numeric column, then use Prophet to estimate future values with an uncertainty interval. |
| Insight Center | Ask the local model to suggest patterns and follow-up analyses; inspect numeric outliers using a z-score rule. |
| Report Builder | Generate a downloadable PDF containing dataset summaries, analysis and insights. |

## How it works

```mermaid
flowchart TD
    A[CSV or Excel upload] --> B[Load, profile and preprocess data]
    B --> C[Dashboard and Data Explorer]
    B --> D[Schema context and question intent]
    D --> E[Local DeepSeek-Coder via Ollama]
    E --> F[Extract and validate generated Python]
    F --> G[Execute against a DataFrame copy]
    G --> H[Results, charts and follow-up insights]
    F -->|Validation error / retry| E
    G -->|Execution error / retry| E
    B --> I[Prophet forecasting]
    B --> J[Insight Center]
    H --> K[PDF Report Builder]
    J --> K
```

The query pipeline detects intent, builds a schema-aware prompt, requests Python from Ollama, checks syntax and selected blocked operations, then executes the generated code on a copy of the dataset. Validation or execution errors are fed back to the model for up to three attempts.

## Getting started

### 1. Prerequisites

- Python 3.12 is recommended for a fresh environment.
- [Ollama](https://ollama.com/download) installed locally.
- A few gigabytes of free disk space for the model; a compatible GPU can help with response speed.
- Internet is required for the initial installation and model download, not for the intended local inference workflow.

### 2. Download the model

Open a terminal and run:

```bash
ollama pull deepseek-coder:6.7b-instruct-q4_K_M
ollama list
```

If Ollama is not already running, start it in a separate terminal with `ollama serve`. The app expects its chat endpoint at `http://127.0.0.1:11434/api/chat`.

The model name and endpoint can be configured in `config.py`. The original client uses GPU offloading settings in `nlq/ollama_client.py`; adjust those for your hardware if necessary.

### 3. Install Python dependencies

Download or clone this repository and open its root folder (the folder containing `appss.py`) in a terminal.

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

PDF chart export uses Kaleido, which requires a compatible Chrome or Chromium installation. If needed, refer to [Plotly's static export setup](https://plotly.com/python/static-image-export/).

### 4. Run AIDAA

Windows:

```powershell
.\.venv\Scripts\python.exe -m streamlit run appss.py
```

macOS / Linux:

```bash
.venv/bin/python -m streamlit run appss.py
```

Or, from an already configured Python environment:

```bash
streamlit run appss.py
```

Open **http://localhost:8501** in your browser. The included Streamlit configuration binds the server to the local loopback interface.

### 5. Try a demo

Upload [sample_data/sales_demo.csv](sample_data/sales_demo.csv), a synthetic sales dataset with 120 days of records (480 rows) and columns for date, region, product, sales, quantity and profit. It contains fictional data and no customer records.

Try asking:

- What is the total sales amount?
- Which region has the highest total sales?
- Show total sales by product.
- What is the average profit by region?

For a forecast, open Forecast Studio, choose **Date** and **Sales**, and select daily aggregation.

## Application preview

### AI Copilot

![AI Copilot question interface](screenshots/ai-copilot.png)

### Example analysis result

![Example top-products-by-revenue output from an earlier demo](screenshots/query-result.png)

### Insight Center

![Example locally generated suggestions for follow-up analysis](screenshots/ai-insights.png)

These screenshots are from the author's earlier local demonstration using a different sales dataset. They illustrate the interface and examples of output, not a performance benchmark. The bundled synthetic dataset is provided so reviewers can try the app without external data.

## Challenges and lessons

- **Incorrect column names:** The model sometimes referred to columns that were not in the uploaded file. I added dataset schema context, column aliases, and clarification/retry logic to reduce these errors.
- **Date formats:** Real spreadsheets store dates in different formats. I added date detection and several parsing formats to support time-series analysis.
- **Local inference:** I connected to Ollama's chat endpoint and worked with GPU settings to run a quantized model locally.
- **Making the interface simple:** I combined upload, questions, visualizations and reporting into a single UI so the user does not need to write code.

These challenges taught me that getting AI to generate code is only part of the problem. The result needs to be relevant to the question and checked against the underlying data.

## Project structure

```text
.
├── appss.py                   # Main Streamlit application
├── config.py                  # Model and execution settings
├── analytics/
│   ├── auto_viz.py            # Plotly chart rendering
│   └── insight_engine.py      # Model-generated suggestions and outliers
├── core/
│   ├── data_loader.py         # CSV and Excel ingestion
│   ├── schema_analyzer.py     # Roles, aliases and domain detection
│   ├── preprocessor.py        # Date preprocessing
│   ├── code_extractor.py      # Output extraction and basic validation
│   └── code_executor.py       # Generated Python execution
├── forecasting/
│   ├── time_series.py         # Prophet forecasting
│   └── explainability.py      # Optional SHAP helper
├── nlq/
│   ├── intent_classifier.py   # Question intent routing
│   ├── ollama_client.py       # Local Ollama chat client
│   ├── prompt_builder.py      # Schema-aware prompts
│   └── pipeline.py            # Query, validation, retries and results
├── reports/
│   └── report_generator.py    # PDF report generation
├── assets/
├── screenshots/
├── sample_data/
└── requirements.txt
```

## Publication and my contribution

My faculty member, Banu Kranthi, appreciated the project and developed a book based on it. I provided the technical project documentation, including the architecture, implementation and local LLM workflow, and was included as a co-author.

- **Book:** *AI Data Analysis Assistant (AIDAA) Using Local LLMs*
- **Publisher:** Eliva Press
- **Published:** September 2026
- **ISBN:** 978-99993-5-358-8

My contribution to AIDAA covers the project concept, software implementation, integration of the local model and technical documentation.

## Limitations and responsible use

AIDAA is an academic prototype, not a production system.

- A language model can generate incorrect code or misleading insights even when that code runs successfully. Check important results against the dataset. Missing or ambiguous columns and unusual dates can still cause errors.
- The code executor uses Python `exec`, a token blocklist and restricted builtins. This is **not a security sandbox**: generated code can still access capabilities through Python libraries, and the thread timeout does not terminate a running thread. Run only locally in a disposable, low-privilege environment with trusted sample data and trusted inputs. Do not expose the service to other users or upload confidential data.
- The original sidebar displays the development machine's RTX 3050 label and static readiness indicators; these are not live hardware or model-health measurements.
- Forecasts depend on available data and are estimates, not guarantees. The current Prophet implementation requires at least ten observations after aggregation.
- A future version should strengthen missing-column handling, isolate model-generated execution and add repeatable accuracy testing. Packaging checks are not a benchmark of model quality.


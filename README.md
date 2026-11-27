# Kaboodle Learning - AI Text & Voice to SQL Assistant

A lightweight Streamlit web application that converts natural language questions and voice commands into SQLite queries using Groq's LLM (`openai/gpt-oss-120b`) and Whisper (`whisper-large-v3`).

## Features
- **Voice-to-Text:** Record queries directly in the browser via `st.audio_input` and transcribe using Groq Whisper.
- **Natural Language to SQL:** Generates SQLite queries dynamically using database schema extracted from `sqlite_master`.
- **Query Execution & Security:** Executes read-only queries with strict `SELECT` guardrails.
- **Data & Visualization:** Displays query results as interactive dataframes and automatic bar charts for numeric aggregations.

## Tech Stack
- Python 3
- Streamlit
- SQLite3
- Groq Cloud API (Whisper & LLM)
- Pandas

## Setup & Installation

1. **Clone repository:**
   ```bash
   git clone https://github.com/shivanshu-d/kaboodle-sql-app.git
   cd kaboodle-sql-app
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment:**
   Create a `.env` file in the project root:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. **Run the Application:**
   ```bash
   streamlit run app.py
   ```

---
**Author:** Shivanshu

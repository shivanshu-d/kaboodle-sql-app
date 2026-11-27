import os
import sqlite3
import pandas as pd
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

st.set_page_config(page_title="Kaboodle SQL Assistant", page_icon="🎓", layout="wide")
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error("GROQ_API_KEY is not set. Please add it to your .env file.")
    st.stop()

client = Groq(api_key=api_key)
DB_PATH = "kaboodle_learning.db"


def get_schema():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = cursor.fetchall()
    conn.close()
    return "\n\n".join(row[1] for row in tables if row[1])


def transcribe_audio(audio_file):
    transcription = client.audio.transcriptions.create(
        file=(audio_file.name, audio_file.read()),
        model="whisper-large-v3"
    )
    return transcription.text.strip()


def generate_sql(question, schema):
    prompt = f"""You are an SQLite expert for an educational analytics database.
Database schema:
{schema}

Convert this question into a single valid SQLite query:
Question: "{question}"

Rules:
- Return ONLY the raw SQL query.
- Do not include markdown formatting or backticks.
- Only SELECT statements are allowed.
"""
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    sql = response.choices[0].message.content.strip()
    return sql.replace("```sql", "").replace("```", "").strip()


def execute_sql(sql):
    first_word = sql.strip().split()[0].upper() if sql.strip() else ""
    if first_word != "SELECT":
        return None, "Security Guardrail: Only SELECT queries are permitted."

    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(sql, conn)
        conn.close()
        return df, None
    except Exception as err:
        return None, str(err)


# Sidebar with database info and quick sample prompts
with st.sidebar:
    st.title("🎓 Kaboodle Learning")
    st.markdown("Natural Language & Voice SQL Assistant for student analytics.")

    st.subheader("Database Tables")
    conn = sqlite3.connect(DB_PATH)
    table_names = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';", conn)
    conn.close()
    for name in table_names["name"]:
        st.markdown(f"- `{name}`")

    st.subheader("Sample Questions")
    samples = [
        "Show top 5 students with the highest marks",
        "List all courses and their instructors",
        "What is the average attendance rate by semester?",
        "Count the number of students in each grade level"
    ]
    for sample in samples:
        if st.button(sample, key=f"btn_{sample}"):
            st.session_state["user_query"] = sample


# Main area
st.title("AI Text & Voice to SQL Assistant")
st.caption("Ask questions using your voice or plain English to query the database.")

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("##### 🎤 Speak your question")
    audio_data = st.audio_input("Record audio")
    if audio_data is not None:
        with st.spinner("Transcribing voice with Whisper..."):
            transcribed = transcribe_audio(audio_data)
            st.session_state["user_query"] = transcribed

with col2:
    st.markdown("##### ⌨️ Or type your question")
    current_val = st.session_state.get("user_query", "")
    typed = st.text_input("Enter your question:", value=current_val, key="input_box")
    if typed and typed != st.session_state.get("user_query"):
        st.session_state["user_query"] = typed

query = st.session_state.get("user_query", "").strip()

if query:
    st.divider()
    st.markdown(f"**Current Query:** `{query}`")

    schema = get_schema()
    with st.spinner("Generating SQL query..."):
        sql_query = generate_sql(query, schema)

    st.subheader("Generated SQL Query")
    st.code(sql_query, language="sql")

    df, error = execute_sql(sql_query)
    if error:
        st.error(f"Error: {error}")
    elif df is not None:
        st.subheader(f"Query Results ({len(df)} rows)")
        st.dataframe(df, use_container_width=True)

        # Automatic chart visualization for numeric aggregations
        numeric_cols = df.select_dtypes(include=["number"]).columns
        non_numeric_cols = df.select_dtypes(exclude=["number"]).columns
        if len(numeric_cols) > 0 and len(non_numeric_cols) > 0 and len(df) > 1:
            st.subheader("Visualization")
            chart_data = df.set_index(non_numeric_cols[0])[numeric_cols[0]]
            st.bar_chart(chart_data)

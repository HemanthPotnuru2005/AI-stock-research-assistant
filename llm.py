import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from tools import all_tools

load_dotenv()

# Fallback to Streamlit Cloud Secrets when .env is not present
try:
    import streamlit as st
    for key in ("GROQ_API_KEY", "TAVILY_API_KEY"):
        if not os.getenv(key) and key in st.secrets:
            os.environ[key] = st.secrets[key]
except Exception:
    pass

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0, max_tokens=2000)

llm_with_tools = llm.bind_tools(all_tools)
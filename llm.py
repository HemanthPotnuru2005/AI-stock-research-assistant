from dotenv import load_dotenv
from langchain_groq import ChatGroq
from tools import all_tools

load_dotenv()

llm = ChatGroq(model = "openai/gpt-oss-20b",temperature=0,max_tokens=2000)

llm_with_tools = llm.bind_tools(all_tools)
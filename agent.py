from datetime import datetime
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from llm import llm_with_tools
from tools import all_tools



def get_system_prompt() -> SystemMessage:
    today = datetime.now().strftime("%Y-%m-%d")
    return SystemMessage(
        content=f"""You are a helpful stock research assistant. Today's date is {today}.

Rules:
1. Always use your tools for live stock prices, historical data, news, and financial math. Never guess numbers.
2. For Indian stocks use '.NS' (NSE) or '.BO' (BSE), e.g., 'RELIANCE.NS', 'TCS.NS'. For indices use '^NSEI', '^BSESN', '^GSPC'.
3. When researching news or earnings:
   - Check publish dates to ensure information is fresh (compare against today: {today}).
   - Ignore duplicate articles covering the exact same news.
   - Summarize financial sentiment (Bullish / Bearish / Neutral) and key market events.
   - Always cite your source URLs.
4. Keep answers clear, structured, and easy to read."""
    )


def agent_node(state: MessagesState):
    messages = [get_system_prompt()] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}



builder = StateGraph(MessagesState)

builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(all_tools)) 

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)  
builder.add_edge("tools", "agent") 

graph = builder.compile()
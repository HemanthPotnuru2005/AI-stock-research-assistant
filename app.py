import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from agent import graph

st.set_page_config(page_title="Stock research agent")
st.title("Stock research agent")
st.caption("Ask about Indian (.NS/.BO) or global stocks, market news, or financial calculations.")

# Keep chat history in session state across reruns
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.button(
        "Clear chat",
        icon=":material/delete_sweep:",
        width="stretch",
        on_click=lambda: st.session_state.messages.clear(),
    )

# Display previous messages
for msg in st.session_state.messages:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

# Chat input (disables while the agent is working)
if prompt := st.chat_input("Ask about a stock, news, or calculation", submit_mode="disable"):
    user_msg = HumanMessage(content=prompt)
    st.session_state.messages.append(user_msg)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status(":shimmer[Researching]", type="compact") as status:
            result = graph.invoke({"messages": st.session_state.messages})
            status.update(label="Done", state="complete")

        reply = result["messages"][-1]
        st.markdown(reply.content)

    # Save only the clean user + assistant turn for display, or keep full history
    st.session_state.messages.append(AIMessage(content=reply.content))
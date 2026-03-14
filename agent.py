# agent.py
import os
import requests
from typing import TypedDict, Annotated
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver 

load_dotenv()

# 1. State Definition
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# 2. The Weather Tool
@tool
def get_weather(city: str):
    """ALWAYS use this tool to get the weather for a city."""
    try:
        url = f"https://wttr.in/{city}?format=3"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        print(response.text.strip())
        return response.text.strip()
    except Exception:
        return f"Sorry, I couldn't fetch the weather for {city}."

# 3. The Logic Node (with your context slicing)
def process(state: AgentState):
    # Ensure System Message is always index 0
    system_message = state["messages"][0]
    # Keep last 10 messages for context efficiency
    recent_history = [m for m in state["messages"][-10:] if not isinstance(m, SystemMessage)]
    messages_to_send = [system_message] + recent_history
    
    response = llm.invoke(messages_to_send)
    return {"messages": [response]}

# 4. Build the Graph
tools = [get_weather]
llm = ChatGroq(model_name="llama-3.1-8b-instant").bind_tools(tools, parallel_tool_calls=False)

builder = StateGraph(AgentState)
builder.add_node("process", process)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "process")
builder.add_conditional_edges("process", tools_condition)
builder.add_edge("tools", "process")

# MemorySaver allows the agent to have memory per thread_id
memory = MemorySaver()
agent = builder.compile(checkpointer=memory)

# Initial System Prompt
SYSTEM_PROMPT = SystemMessage(content="""You are a strict weather assistant. 
1. ONLY call 'get_weather' if a city is named. 
2. Answer small talk normally. 
3. Never guess a city.""")
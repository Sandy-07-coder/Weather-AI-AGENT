# server.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from agent import agent, SYSTEM_PROMPT

app = FastAPI(title="Weather Agent API")

# Request Model
class ChatInput(BaseModel):
    message: str
    thread_id: str  # Unique ID for each user or conversation

@app.post("/chat")
async def chat(input_data: ChatInput):
    try:
        config = {"configurable": {"thread_id": input_data.thread_id}}
        
        # Check if this is a new thread to inject the System Message
        state = agent.get_state(config)
        if not state.values:
            # First time user? Start with the System Message
            initial_input = {"messages": [SYSTEM_PROMPT, HumanMessage(content=input_data.message)]}
            result = await agent.ainvoke(initial_input, config=config)
        else:
            # Ongoing conversation
            result = await agent.ainvoke(
                {"messages": [HumanMessage(content=input_data.message)]}, 
                config=config
            )

        # Return the last AI message
        return {"response": result["messages"][-1].content}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def read_root():
    return {"message": "Weather Agent API is live!"}
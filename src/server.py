from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import asyncio

from src.mcp_bridge import MCPToolBridge
from src.graph import build_enterprise_agent
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage

app = FastAPI(title="Enterprise Agent Service")

# --- Global State for the Bridge ---
# In production, you'd manage this via FastAPI lifespan events
bridge = MCPToolBridge("http://localhost:8080/sse")
agent_executor = None

@app.on_event("startup")
async def startup_event():
    global agent_executor
    print("🔌 Connecting to MCP Server...")
    await bridge.connect()
    tools = await bridge.get_langchain_tools()
    agent_executor = build_enterprise_agent(tools)
    print("✅ Agent Service Ready")

@app.on_event("shutdown")
async def shutdown_event():
    await bridge.disconnect()

# --- Request/Response Models ---
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default-session"

class ChatResponse(BaseModel):
    content: str
    role: str = "assistant"

# --- API Endpoints ---
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not agent_executor:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    # Re-inject our enterprise instructions
    inputs = {
        "messages": [
            SystemMessage(content="You are an enterprise data agent. Provide concise, factual answers based on tool results."),
            HumanMessage(content=request.message)
        ]
    }

    try:
        # Run the graph (using invoke for a single final response)
        # We pass the recursion limit as part of the config
        result = await agent_executor.ainvoke(
            inputs, 
            config={"recursion_limit": 10, "configurable": {"thread_id": request.session_id}}
        )
        
        # Get the very last message from the result
        final_msg = result["messages"][-1]
        
        return ChatResponse(content=final_msg.content)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
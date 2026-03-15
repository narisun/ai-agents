import asyncio
from src.mcp_bridge import MCPToolBridge
from src.graph import build_enterprise_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.errors import GraphRecursionError

async def main():
    mcp_url = "http://localhost:8080/sse"
    print(f"🔌 Connecting to Data MCP Server at {mcp_url}...")
    
    bridge = MCPToolBridge(mcp_url)
    await bridge.connect()
    
    try:
        tools = await bridge.get_langchain_tools()
        print(f"🛠️  Loaded {len(tools)} tools dynamically from MCP.")
        
        agent = build_enterprise_agent(tools)
        print("🧠 Agent initialized and ready.\n")
        
        # We explicitly ban it from making up tools to talk to the user.
        system_instruction = """You are an expert database agent. 
        CRITICAL RULES:
        1. Use 'execute_read_query' to fetch data.
        2. Once you have the data, DO NOT call any more tools.
        3. To answer the user, just write normal conversational text. DO NOT invent fake tools like 'System Online' to give your answer."""
        
        user_prompt = """
        Can you check the database to see if the system is online? 
        Please run a simple 'SELECT 1 as system_check;' query.
        My session_id is '123e4567-e89b-12d3-a456-426614174000'.
        """
        
        print(f"👤 User: {user_prompt.strip()}")
        print("-" * 50)
        
        inputs = {
            "messages": [
                SystemMessage(content=system_instruction),
                HumanMessage(content=user_prompt)
            ]
        }
        
        config = {"recursion_limit": 5}
        
        try:
            async for event in agent.astream(inputs, config=config, stream_mode="values"):
                message = event["messages"][-1]
                message.pretty_print()
        except GraphRecursionError:
            print("\n⚠️ [Circuit Breaker Triggered] The local model got confused and tried to loop, but we caught it gracefully!")
            
    finally:
        await bridge.disconnect()
        print("\n🔌 Disconnected from MCP.")

if __name__ == "__main__":
    asyncio.run(main())
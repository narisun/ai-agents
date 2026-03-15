import json
from langchain_core.tools import StructuredTool
from mcp.client.sse import sse_client
from mcp.client.session import ClientSession

class MCPToolBridge:
    def __init__(self, sse_url: str):
        self.sse_url = sse_url
        self.session = None
        self._exit_stack = None

    async def connect(self):
        """Establish the SSE connection to the MCP Server."""
        from contextlib import AsyncExitStack
        self._exit_stack = AsyncExitStack()
        
        streams = await self._exit_stack.enter_async_context(sse_client(self.sse_url))
        self.session = await self._exit_stack.enter_async_context(ClientSession(streams[0], streams[1]))
        await self.session.initialize()
        return self

    async def disconnect(self):
        """Cleanly close the connection."""
        if self._exit_stack:
            await self._exit_stack.aclose()

    async def get_langchain_tools(self):
        """Fetch all tools from the MCP server and convert them to LangChain tools."""
        if not self.session:
            raise RuntimeError("Must connect() before fetching tools.")
            
        mcp_tools = await self.session.list_tools()
        langchain_tools = []
        
        for tool in mcp_tools.tools:
            # Create a dynamic async function that calls the remote MCP tool
            async def _invoke_tool(query: str, session_id: str, _tool_name=tool.name) -> str:
                try:
                    result = await self.session.call_tool(
                        _tool_name, 
                        arguments={"query": query, "session_id": session_id}
                    )
                    return result.content[0].text
                except Exception as e:
                    return f"Tool Execution Error: {str(e)}"

            # Wrap it in a LangChain StructuredTool
            lc_tool = StructuredTool.from_function(
                func=None, # We only provide the coroutine for async execution
                coroutine=_invoke_tool,
                name=tool.name,
                description=tool.description or f"Executes {_tool_name}",
            )
            langchain_tools.append(lc_tool)
            
        return langchain_tools
import os
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

def build_enterprise_agent(tools: list):
    """Builds a ReAct agent using the LiteLLM proxy and bound MCP tools."""
    
    # Point the LangChain OpenAI client at your local LiteLLM Proxy
    llm = ChatOpenAI(
        model="complex-routing", # Routes to Ollama via your ai-platform setup
        api_key=os.getenv("INTERNAL_API_KEY", "sk-enterprise-local-dev"),
        base_url=os.getenv("LITELLM_BASE_URL", "http://localhost:4000/v1"),
        temperature=0
    )
    
    # Strict instructions for local, smaller models to prevent infinite loops
    system_prompt = """You are an enterprise data agent. 
    Your job is to use your provided tools to answer the user's question.
    CRITICAL INSTRUCTION: Once you have successfully called a tool and received the data, you MUST immediately provide a final conversational response to the user. DO NOT call the tool again after you already have the answer."""
    
    # Create the graph execution loop with the correct modern parameter
    agent_executor = create_react_agent(
        llm, 
        tools, 
        prompt=system_prompt  # <-- Changed this parameter to 'prompt'
    )
    return agent_executor
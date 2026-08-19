from langchain.agents import create_agent
from langchain_python.core.config import anthropic_settings
from langchain_python.tools import tools

agent = create_agent(
    model=f"anthropic:{anthropic_settings.default_model}",
    tools=tools,
    system_prompt="回答问题前，尽量调用 ask_user_question 工具问清需求",
)

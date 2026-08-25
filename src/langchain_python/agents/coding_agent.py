from deepagents import DeepAgentState, create_deep_agent
from langchain.chat_models import init_chat_model
from langchain.messages import RemoveMessage
from langchain_python.core.config import anthropic_settings
from langchain_python.tools import tools
from deepagents.backends import FilesystemBackend
from deepagents.backends.protocol import BackendProtocol, SandboxBackendProtocol

model = init_chat_model(
    model=anthropic_settings.default_model,
    model_provider="anthropic",
    thinking={"type": "disabled"},
)


agent = create_deep_agent(
    model=model,
    tools=tools,
    backend=FilesystemBackend("/Users/yuanjin/工作/课/录播课/AI/langchain-python/temp"),
)

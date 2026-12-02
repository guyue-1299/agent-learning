import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

MODEL = "deepseek-chat"

def chat(messages: list[dict], temperature: float = 0.2) -> str:
    """普通对话接口"""
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature
    )
    return response.choices[0].message.content

def stream_chat_sse(messages: list[dict], temperature: float = 0.2):
    """流式对话接口 (返回 SSE 格式)"""
    stream = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature,
        stream=True
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            # 替换换行符，防止破坏 SSE 格式
            clean_chunk = delta.replace("\n", " ")
            yield f"data: {clean_chunk}\n\n"
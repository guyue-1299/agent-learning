import os
from openai import OpenAI
from dotenv import load_dotenv

# 加载 .env 文件里的环境变量
load_dotenv()

# 初始化客户端，注意 base_url 指向 DeepSeek
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

MODEL = "deepseek-chat"

def chat(messages: list[dict], temperature: float = 0.2) -> str:
    """
    发送对话请求并获取回复
    messages: 对话历史，格式如 [{"role": "user", "content": "你好"}]
    temperature: 采样温度，越低越严谨，越高越有创造力
    """
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature
    )
    
    # 返回模型生成的文本
    return response.choices[0].message.content

if __name__ == "__main__":
    # 测试一下
    test_messages = [
        {"role": "system", "content": "你是一个幽默的编程助教。"},
        {"role": "user", "content": "请用一句话解释什么是递归。"}
    ]
    print("AI 正在思考...")
    reply = chat(test_messages)
    print(f"AI 回复：\n{reply}")
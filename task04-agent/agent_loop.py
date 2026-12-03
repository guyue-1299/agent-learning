import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"), 
    base_url="https://api.deepseek.com"
)
MODEL = "deepseek-chat"

def get_weather(city: str) -> str:
    if "北京" in city:
        return "北京今天晴天，气温 25 度，微风。"
    elif "上海" in city:
        return "上海今天多云，气温 28 度，有阵雨。"
    return f"抱歉，查不到 {city} 的天气数据。"

def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

available_tools = {
    "get_weather": get_weather,
    "get_current_time": get_current_time
}

tools_definition = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称，如北京"}
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "获取当前的日期和时间",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

def run_agent(user_input: str, max_steps: int = 5):
    messages = [{"role": "user", "content": user_input}]
    
    for step in range(max_steps):
        print(f"\n--- 第 {step + 1} 步：请求大模型 ---")
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools_definition,
            temperature=0.1
        )
        
        msg = response.choices[0].message
        messages.append(msg)
        
        if not msg.tool_calls:
            print("🤖 模型最终回复：", msg.content)
            return msg.content
            
        print(f"🛠️ 模型请求调用 {len(msg.tool_calls)} 个工具：")
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            args_str = tool_call.function.arguments
            print(f"   -> 工具名: {func_name}, 参数: {args_str}")
            
            func = available_tools.get(func_name)
            try:
                args = json.loads(args_str) if args_str else {}
                result = func(**args)
            except Exception as e:
                result = f"工具执行出错: {e}"
                
            print(f"   <- 工具返回: {result}")
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })
            
    print("⚠️ 达到最大步数限制，强制结束。")
    return None

if __name__ == "__main__":
    print("=== 开始测试 Agent ===")
    question = "上海今天天气怎么样？现在几点了？"
    print(f"用户提问: {question}")
    run_agent(question)
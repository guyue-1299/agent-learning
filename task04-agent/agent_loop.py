import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")
MODEL = "deepseek-chat"

# ==========================================
# 1. 定义真实的本地工具（Python 函数）
# ==========================================
def get_weather(city: str) -> str:
    """查询城市天气"""
    if "北京" in city:
        return "北京今天晴天，气温 25 度，微风。"
    elif "上海" in city:
        return "上海今天多云，气温 28 度，有阵雨。"
    return f"抱歉，查不到 {city} 的天气数据。"

def get_current_time() -> str:
    """获取当前时间"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 把工具名和真实函数映射起来，方便程序调用
available_tools = {
    "get_weather": get_weather,
    "get_current_time": get_current_time
}

# ==========================================
# 2. 用 JSON Schema 向大模型“推销”这些工具
# ==========================================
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
            "parameters": {"type": "object", "properties": {}} # 无参数
        }
    }
]

# ==========================================
# 3. 核心 Agent 循环
# ==========================================
def run_agent(user_input: str, max_steps: int = 5):
    messages = [{"role": "user", "content": user_input}]
    
    for step in range(max_steps):
        print(f"\n--- 第 {step + 1} 步：请求大模型 ---")
        
        # 把工具定义发给模型
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools_definition,
            temperature=0.1
        )
        
        msg = response.choices[0].message
        messages.append(msg) # 把模型的回复（可能包含调用请求）加入历史
        
        # 如果模型没有调用工具，直接输出最终答案并结束
        if not msg.tool_calls:
            print("🤖 模型最终回复：", msg.content)
            return msg.content
            
        # 如果模型请求调用工具
        print(f"🛠️ 模型请求调用 {len(msg.tool_calls)} 个工具：")
        
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            args_str = tool_call.function.arguments
            print(f"   -> 工具名: {func_name}, 参数: {args_str}")
            
            # 执行本地函数
            func = available_tools.get(func_name)
            try:
                args = json.loads(args_str) if args_str else {}
                result = func(**args)
            except Exception as e:
                result = f"工具执行出错: {e}"
                
            print(f"   <- 工具返回: {result}")
            
            # 把工具的执行结果塞回 messages，告诉模型
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })
            
    print("⚠️ 达到最大步数限制，强制结束。")
    return None

if __name__ == "__main__":
    # 复合测试：同时问天气和时间
    question = "上海今天天气怎么样？现在几点了？"
    print(f"用户提问: {question}")
    run_agent(question)
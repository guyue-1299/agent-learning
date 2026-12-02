import json
import os
from pydantic import BaseModel, Field, ValidationError
from tenacity import retry, stop_after_attempt, wait_fixed
from app.llm_client import client, MODEL

class UserInfo(BaseModel):
    name: str
    age: int
    skills: list[str]

# 读取提示词文件
def load_prompt(version: str) -> str:
    with open(f"prompts/{version}.md", "r", encoding="utf-8") as f:
        return f.read()

# 记录失败样例
def save_failure(raw_text: str, error_msg: str):
    os.makedirs("failures", exist_ok=True)
    with open("failures/fail_log.txt", "a", encoding="utf-8") as f:
        f.write(f"--- ERROR ---\n{error_msg}\n--- RAW OUTPUT ---\n{raw_text}\n\n")

# 工业级重试：最多试 2 次，每次间隔 1 秒
@retry(stop=stop_after_attempt(2), wait=wait_fixed(1), reraise=True)
def extract_info(text: str, prompt_version: str = "v1"):
    prompt = load_prompt(prompt_version)
    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": text}
    ]
    
    print(f"--- 正在使用 {prompt_version} 尝试请求... ---")
    resp = client.chat.completions.create(
        model=MODEL, messages=messages, temperature=0.1
        # 注意：这里我们故意先不加 response_format，测试提示词的鲁棒性
    )
    
    raw_text = resp.choices[0].message.content
    
    # 打印 Token 消耗成本
    print(f"💰 成本统计 -> 输入: {resp.usage.prompt_tokens}, 输出: {resp.usage.completion_tokens}, 总计: {resp.usage.total_tokens}")
    
    try:
        # 尝试解析
        data = json.loads(raw_text)
        return UserInfo(**data)
    except (json.JSONDecodeError, ValidationError) as e:
        print(f"❌ 解析失败: {e}")
        save_failure(raw_text, str(e)) # 记录到本地
        raise e # 抛出异常，触发 tenacity 重试

if __name__ == "__main__":
    test_text = "我是王五，今年 20 岁，精通 Java 和 Docker。"
    
    print("========== 测试 v1 提示词 (大概率失败) ==========")
    try:
        res = extract_info(test_text, "v1")
        print("✅ 提取成功:", res)
    except Exception:
        print("🚨 v1 彻底失败，记录已保存。")
    
    print("\n========== 切换 v2 提示词 (大概率成功) ==========")
    try:
        res2 = extract_info(test_text, "v2")
        print("✅ 提取成功:", res2)
    except Exception:
        print("🚨 v2 依然失败。")
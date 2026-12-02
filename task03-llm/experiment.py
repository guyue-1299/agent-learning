import json
from app.llm_client import chat

# ==========================================
# 实验一：对比 temperature 对输出的影响
# ==========================================
print("=== 实验一：Temperature 对比 ===")
prompt = "请用一句话给我讲个冷笑话。"

print("\n[Temperature = 0.1] 严谨模式：")
print(chat([{"role": "user", "content": prompt}], temperature=0.1))

print("\n[Temperature = 0.9] 放飞模式：")
print(chat([{"role": "user", "content": prompt}], temperature=0.9))


# ==========================================
# 实验二：强制结构化输出 (JSON)
# ==========================================
print("\n=== 实验二：结构化输出 ===")
# 核心技巧：在 System Prompt 里强烈约束格式，并给出示例 (Few-shot)
json_system_prompt = """
你是一个信息抽取助手。请从用户输入的文本中提取信息，并且**只能输出纯 JSON 格式**。
格式要求：
{
  "name": "姓名",
  "age": 年龄(数字),
  "skills": ["技能1", "技能2"]
}
不要输出任何解释性文字、不要使用 markdown 代码块包裹。
"""

user_text = "我叫张三，今年22岁，熟练掌握Python和C++，对AI开发很感兴趣。"

messages = [
    {"role": "system", "content": json_system_prompt},
    {"role": "user", "content": user_text}
]

# 使用低温度，保证格式稳定
response_text = chat(messages, temperature=0.1)
print(f"模型原始输出：\n{response_text}")

# 尝试解析 JSON
try:
    data = json.loads(response_text)
    print("\n✅ JSON 解析成功！提取到的数据：")
    print(f"姓名：{data['name']}")
    print(f"年龄：{data['age']}")
    print(f"技能：{', '.join(data['skills'])}")
except json.JSONDecodeError:
    print("\n❌ JSON 解析失败！模型没有输出合法的 JSON。")
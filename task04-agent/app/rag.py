import os
import re
import math
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")
MODEL = "deepseek-chat"

# ==========================================
# 1. 极简 Embedding：使用词频统计转为向量
# ==========================================
def get_words(text):
    # 提取中文字符和英文单词
    return re.findall(r'[\u4e00-\u9fa5]|[a-zA-Z]+', text.lower())

def get_embedding(text):
    words = get_words(text)
    vector = {}
    for w in words:
        vector[w] = vector.get(w, 0) + 1
    return vector

# ==========================================
# 2. 计算余弦相似度
# ==========================================
def cosine_similarity(v1, v2):
    intersection = set(v1.keys()) & set(v2.keys())
    numerator = sum([v1[x] * v2[x] for x in intersection])
    sum1 = sum([v1[x]**2 for x in v1.keys()])
    sum2 = sum([v2[x]**2 for x in v2.keys()])
    denominator = math.sqrt(sum1) * math.sqrt(sum2)
    if not denominator:
        return 0.0
    return float(numerator) / denominator

# ==========================================
# 3. 极简向量数据库 (替代 Chroma)
# ==========================================
db_docs = []
db_ids = []
db_embeddings = []

def ingest(docs: list[str], ids: list[str]):
    for doc, id in zip(docs, ids):
        db_docs.append(doc)
        db_ids.append(id)
        db_embeddings.append(get_embedding(doc))

def retrieve(query: str, k: int = 3):
    query_vec = get_embedding(query)
    scores = []
    for i, doc_vec in enumerate(db_embeddings):
        sim = cosine_similarity(query_vec, doc_vec)
        # 转换为距离 (1 - 相似度)，模拟 Chroma 的返回格式
        dist = round(1.0 - sim, 4)
        scores.append((db_ids[i], db_docs[i], dist))
    
    # 按距离从小到大排序（距离越小越相似）
    scores.sort(key=lambda x: x[2])
    return scores[:k]

# ==========================================
# 4. RAG 生成回答
# ==========================================
def answer(query: str) -> str:
    hits = retrieve(query)
    context = "\n".join(f"[{i}] {d}" for i, d, _ in hits)
    prompt = f"根据以下资料回答，必须标注来源编号，不要编造资料外的事实。\n资料：\n{context}\n问题：{query}"
    
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content or ""

if __name__ == "__main__":
    print("📥 正在将文档存入向量数据库...")
    
    docs = [
        "红岩网校任务四要求在1月17日前提交。",
        "Agent 方向的核心是构建可靠、可评测的智能体系统。",
        "C++ 是一门高性能的编程语言，常用于算法竞赛。",
        "DeepSeek 是目前国内非常优秀的大模型。"
    ]
    ids = ["doc1", "doc2", "doc3", "doc4"]
    
    ingest(docs, ids)
    print("✅ 文档入库完成！\n")
    
    question = "红岩网校的任务什么时候交？"
    print(f"用户提问：{question}")
    
    print("\n--- 检索到的片段及相似度 ---")
    for i, d, dist in retrieve(question):
        print(f"ID: {i}, 相似度距离: {dist:.4f}, 内容: {d}")
        
    print("\n--- 大模型最终回答 ---")
    print(answer(question))
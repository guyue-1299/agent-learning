from app.llm_client import client, MODEL
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import json

from app.llm_client import chat, stream_chat_sse

app = FastAPI(title="Task03 LLM API")

class QARequest(BaseModel):
    question: str

class QAResponse(BaseModel):
    question: str
    answer: str
    confidence: float

# ==========================================
# 接口 1：结构化输出 + 重试机制
# ==========================================
@app.post("/qa", response_model=QAResponse)
def ask_question(req: QARequest):
    system_prompt = """
    你是问答助手。请只输出 JSON，字段：question, answer, confidence。
    示例：
    输入：什么是HTTP？
    输出：{"question":"什么是HTTP？","answer":"HTTP是超文本传输协议","confidence":0.9}
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": req.question}
    ]
    
    # 第 1 次尝试 (带 json 模式)
    try:
        resp = client.chat.completions.create(
            model=MODEL, messages=messages, temperature=0.2,
            response_format={"type": "json_object"}
        )
        raw = resp.choices[0].message.content
        return QAResponse(**json.loads(raw))
    except Exception:
        # 第 2 次重试
        messages.append({"role": "user", "content": "上面的输出不是合法 JSON，请只输出合法 JSON。"})
        resp2 = client.chat.completions.create(
            model=MODEL, messages=messages, temperature=0.2,
            response_format={"type": "json_object"}
        )
        raw2 = resp2.choices[0].message.content
        return QAResponse(**json.loads(raw2))


# ==========================================
# 接口 2：流式打字机
# ==========================================
@app.get("/stream")
def stream_answer(q: str = Query(..., description="你的问题")):
    messages = [{"role": "user", "content": q}]
    # 直接把生成器传给 StreamingResponse
    return StreamingResponse(stream_chat_sse(messages), media_type="text/event-stream")
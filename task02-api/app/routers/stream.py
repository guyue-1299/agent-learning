import asyncio
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

router = APIRouter(tags=["stream"])

async def event_generator():
    for i in range(5):
        # 模拟大模型一个字一个字蹦出来
        yield f"data: 这是第 {i} 块数据\n\n"
        await asyncio.sleep(0.5)

@router.get("/stream")
async def stream():
    return StreamingResponse(event_generator(), media_type="text/event-stream")
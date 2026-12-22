"""로컬 챗 화면. OBot PR(obot_rag/)이 있으면 그 봇에, 없으면 CSV 연습 모드로 연결."""
import csv
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from obot_rag.router import router as obot_router

BASE = Path(__file__).parent
load_dotenv(BASE / ".env")

app = FastAPI()
app.include_router(obot_router)
LIVE = (BASE / "obot_rag").is_dir()
if LIVE:
    from obot_rag.router import router

    app.include_router(router)

with open(BASE / "cafe_menu.csv", encoding="utf-8-sig") as f:
    MENU = list(csv.DictReader(f))


class Ask(BaseModel):
    message: str


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")


@app.get("/mode")
def mode():
    return {"live": LIVE}


@app.post("/demo/chat")
def demo_chat(req: Ask):
    q = req.message.replace(" ", "")
    hits = [m for m in MENU
            if m["name"].replace(" ", "") in q or m["category"] in q]
    if not hits:
        return {"answer": "연습 모드는 메뉴 이름이나 종류(커피, 라떼, 에이드, 티, 스무디, 디저트, 식사)만 찾아요."}
    lines = [f"{m['name']} {int(m['price']):,}원 · 알레르기: {m['allergens']}" for m in hits]
    return {"answer": "\n".join(lines)}

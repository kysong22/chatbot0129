"""
키워드로 구글 뉴스를 검색하고 요약해 주는 API (Gemini 연동)
"""
import os
import re
import urllib.parse

import feedparser
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

app = FastAPI(title="뉴스 검색 챗봇 API")

_frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(_frontend_path):
    app.mount("/static", StaticFiles(directory=_frontend_path), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchRequest(BaseModel):
    keyword: str


class NewsItem(BaseModel):
    title: str
    link: str
    published: str
    summary: str
    source: str


class GeminiChatRequest(BaseModel):
    message: str
    news: list[NewsItem]


def strip_html(text: str) -> str:
    """HTML 태그 제거"""
    if not text:
        return ""
    clean = re.sub(r"<[^>]+>", " ", text)
    return " ".join(clean.split())


def parse_google_news_source(title: str) -> str:
    """구글 뉴스 제목에서 출처 추출 (예: "기사제목 - 연합뉴스" -> "연합뉴스")"""
    if " - " in title:
        return title.split(" - ")[-1].strip()
    return ""


def fetch_google_news(keyword: str, max_results: int = 10) -> list[dict]:
    """구글 뉴스 RSS로 키워드 검색 (한국어)"""
    encoded = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=ko&gl=KR&ceid=KR:ko"
    feed = feedparser.parse(url)

    if feed.bozo and not feed.entries:
        raise HTTPException(status_code=502, detail="뉴스를 가져오는 데 실패했습니다.")

    results = []
    for entry in feed.entries[:max_results]:
        title = strip_html(entry.get("title", ""))
        summary = strip_html(entry.get("summary", "")) or title
        source = parse_google_news_source(title)
        # 제목에서 출처 부분 제거한 순수 제목
        if source and title.endswith(f" - {source}"):
            title = title[: -(len(source) + 3)].strip()

        results.append(
            {
                "title": title,
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": summary[:500] if len(summary) > 500 else summary,
                "source": source,
            }
        )
    return results


@app.get("/health")
def health():
    """웹 배포 시 헬스 체크용"""
    return {"status": "ok"}


@app.get("/")
def root():
    index_path = os.path.join(_frontend_path, "index.html")
    if os.path.isfile(index_path):
        return FileResponse(index_path)
    return {"message": "뉴스 검색 챗봇 API", "docs": "/docs"}


@app.post("/api/search", response_model=list[NewsItem])
def search_news(request: SearchRequest):
    """키워드로 구글 뉴스 10건 검색 후 요약 정보 반환"""
    keyword = request.keyword.strip()
    if not keyword:
        raise HTTPException(status_code=400, detail="키워드를 입력해 주세요.")

    try:
        items = fetch_google_news(keyword, max_results=10)
        if not items:
            raise HTTPException(
                status_code=404,
                detail=f"'{keyword}'에 대한 뉴스를 찾지 못했습니다.",
            )
        return items
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"검색 중 오류가 발생했습니다: {str(e)}",
        )


def _build_news_context(news: list[dict]) -> str:
    """뉴스 목록을 Gemini용 텍스트로 변환"""
    lines = []
    for i, n in enumerate(news, 1):
        lines.append(f"[{i}번] 제목: {n.get('title', '')}\n요약: {n.get('summary', '')}\n출처: {n.get('source', '')}")
    return "\n\n".join(lines)


def _sanitize_error_message(msg: str) -> str:
    """API 키 등 민감 정보가 오류 메시지에 포함되지 않도록 제거"""
    if not msg:
        return "오류가 발생했습니다."
    msg = re.sub(r"AIza[A-Za-z0-9_-]{35}", "[API_KEY_REDACTED]", msg)
    msg = re.sub(r"Bearer\s+[^\s]+", "Bearer [REDACTED]", msg, flags=re.IGNORECASE)
    return msg[:500]


@app.post("/api/gemini/chat")
def gemini_chat(request: GeminiChatRequest):
    """수집된 뉴스와 사용자 메시지를 Gemini에 보내 답변 반환. API 키는 환경 변수에서만 읽음."""
    if not GEMINI_AVAILABLE:
        raise HTTPException(status_code=503, detail="Gemini 패키지가 설치되지 않았습니다. pip install google-generativeai")
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key or not api_key.strip():
        raise HTTPException(status_code=503, detail="서버에 API 키가 설정되지 않았습니다. (Vercel 등 환경 변수 확인)")
    if not request.news:
        raise HTTPException(status_code=400, detail="수집된 뉴스가 없습니다. 먼저 키워드로 뉴스를 검색해 주세요.")
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="질문을 입력해 주세요.")

    genai.configure(api_key=api_key.strip())
    news_list = [n.model_dump() if hasattr(n, "model_dump") else n for n in request.news]
    context = _build_news_context(news_list)
    prompt = f"""아래는 사용자가 수집한 뉴스 목록입니다. 사용자 질문에 이 뉴스 내용만 참고해서 친절하게 답변해 주세요. 답변은 한국어로 해 주세요.

## 수집된 뉴스
{context}

## 사용자 질문
{request.message.strip()}

## 답변 (뉴스 내용을 바탕으로 간결하게)"""

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        text = response.text if response.text else "답변을 생성하지 못했습니다."
        return {"reply": text}
    except Exception as e:
        safe_msg = _sanitize_error_message(str(e))
        raise HTTPException(status_code=502, detail=f"Gemini 호출 중 오류: {safe_msg}")

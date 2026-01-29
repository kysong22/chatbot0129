# 뉴스 검색 챗봇

키워드를 입력하면 구글에서 관련 뉴스 10건을 검색하고 요약해 주는 챗봇입니다.  
**로컬 실행**과 **웹(인터넷) 배포** 모두 지원합니다.

---

## 웹 배포 (인터넷에 올리기)

챗봇을 **웹으로 배포**하면 공개 URL로 누구나 접속해 사용할 수 있습니다.

### 빠른 배포 (Render.com)

1. 이 프로젝트를 **GitHub** 저장소에 올립니다.
2. [render.com](https://render.com) 가입 → **New → Web Service**
3. GitHub에서 이 저장소 연결 → **Runtime: Docker** 선택 → **Create**
4. 배포 완료 후 `https://<서비스명>.onrender.com` 접속

제미나이(Gemini)를 쓰려면 Render **Dashboard → Environment** 에서 `GOOGLE_API_KEY` 를 추가하세요.

### 상세 절차

**웹 배포 단계별 안내**는 **[DEPLOY.md](DEPLOY.md)** 를 참고하세요.

- GitHub 저장소 올리기
- Render.com / Railway / Docker 배포
- 환경 변수 설정 (GOOGLE_API_KEY)
- 배포 후 확인 및 문제 해결

### 배포 옵션 요약

| 방법 | 설명 |
|------|------|
| **Render.com** | 무료, GitHub 연결 후 Docker 자동 배포, `render.yaml` 지원 |
| **Railway** | 무료 크레딧, GitHub 연결 후 자동 배포 |
| **Docker 직접** | 서버/VPS에서 `docker run` 으로 실행 |

---

## 로컬에서 실행하기

### Docker 사용 시

```bash
docker build -t news-chatbot .
docker run -p 8000:8000 news-chatbot
```

브라우저에서 **http://127.0.0.1:8000** 접속.

### Python으로 직접 실행 시

```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

브라우저에서 **http://127.0.0.1:8000** 접속.

- API 문서: http://127.0.0.1:8000/docs

---

## 프로젝트 구조

- **backend/** – FastAPI 서버, 구글 뉴스 RSS 검색 및 요약 API
- **frontend/** – 챗봇 웹 UI (키워드 입력, 뉴스 10건 요약 표시)
- **Dockerfile** – 웹/클라우드 배포용 이미지
- **render.yaml** – Render.com 배포 설정

## 제미나이(Gemini) 연동

수집한 뉴스에 대해 **제미나이(Gemini)** 로 자유 질문할 수 있습니다.

1. [Google AI Studio](https://aistudio.google.com/apikey)에서 API 키 발급
2. **API 키는 코드/저장소에 넣지 말고**, 배포 환경의 **환경 변수**로만 설정:
   - **Vercel**: Dashboard → Settings → Environment Variables → `GOOGLE_API_KEY` 추가 (Value에 키 입력)
   - **로컬**: `.env` 파일에 `GOOGLE_API_KEY=발급받은_키` (`.env`는 `.gitignore`로 커밋 제외)
3. 백엔드 실행 후 뉴스 검색 → 수집된 뉴스에 대해 질문 입력

> API 키는 서버 환경 변수에서만 읽으며, 프론트엔드로 전달·노출되지 않습니다. 오류 메시지에서도 키가 포함되지 않도록 처리되어 있습니다.

## 기술 스택

- **백엔드**: FastAPI, feedparser (Google News RSS), google-generativeai (Gemini)
- **프론트엔드**: HTML, CSS, JavaScript (다크 테마)

## 참고

- 뉴스는 Google News RSS(한국어)를 사용해 가져옵니다.
- API 키 없이 사용할 수 있습니다.

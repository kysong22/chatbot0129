# 뉴스 검색 챗봇 – 웹 배포 가이드

이 문서는 챗봇을 **웹(인터넷)에 배포**하는 절차를 정리한 것입니다.

---

## 1. 배포 전 준비

### 1.1 GitHub에 올리기

1. [GitHub](https://github.com) 가입 후 새 저장소 생성 (예: `news-chatbot`)
2. 프로젝트 폴더에서 터미널 실행:

```bash
cd c:\Users\admin\Desktop\chatbot
git init
git add .
git commit -m "Initial: 뉴스 검색 챗봇"
git branch -M main
git remote add origin https://github.com/본인아이디/news-chatbot.git
git push -u origin main
```

> `.env` 파일은 `.gitignore`에 있어 커밋되지 않습니다. API 키는 배포 사이트에서 따로 설정합니다.

### 1.2 제미나이(Gemini) 사용 시

- [Google AI Studio](https://aistudio.google.com/apikey)에서 API 키 발급
- 배포 사이트(Render, Railway 등) **환경 변수**에 `GOOGLE_API_KEY` 로 추가 (아래 각 사이트 안내 참고)

---

## 2. Render.com으로 배포 (무료)

1. [render.com](https://render.com) 가입 후 로그인
2. **Dashboard** → **New +** → **Web Service**
3. **Connect a repository** 에서 GitHub 계정 연결 후 이 저장소 선택
4. 설정 확인:
   - **Name**: `news-chatbot` (원하는 이름)
   - **Runtime**: **Docker**
   - **Region**: 가까운 지역 선택
5. **Environment** (환경 변수):
   - **Add Environment Variable**
   - Key: `GOOGLE_API_KEY`  
   - Value: (발급받은 API 키)  
   - 제미나이를 쓰지 않으면 생략 가능
6. **Create Web Service** 클릭 → 빌드 및 배포 진행
7. 완료 후 **사이트 URL** 예: `https://news-chatbot-xxxx.onrender.com`

### 참고

- 무료 플랜은 일정 시간 미사용 시 **슬립**됩니다. 첫 접속 시 깨우는 데 30초~1분 걸릴 수 있습니다.
- `render.yaml` 이 있으면 저장소 연결 시 위 설정이 자동으로 적용됩니다. **Environment**만 Dashboard에서 `GOOGLE_API_KEY` 추가하면 됩니다.

---

## 3. Railway로 배포 (무료 크레딧)

1. [railway.app](https://railway.app) 가입 후 로그인
2. **New Project** → **Deploy from GitHub repo** → 이 저장소 선택
3. 자동으로 Dockerfile 인식 후 빌드·배포 진행
4. **Settings** → **Networking** → **Generate Domain** 클릭 → 공개 URL 생성
5. 제미나이 사용 시: **Variables** 탭에서 `GOOGLE_API_KEY` 추가

---

## 4. Docker로 직접 실행 (본인 서버/VPS)

서버나 PC에 Docker가 있다면:

```bash
# 프로젝트 폴더에서
docker build -t news-chatbot .
docker run -d -p 8000:8000 --name news-chatbot news-chatbot
```

- 제미나이 사용 시: `-e GOOGLE_API_KEY=발급받은키` 추가  
  예: `docker run -d -p 8000:8000 -e GOOGLE_API_KEY=xxx news-chatbot`

접속: `http://서버IP:8000`

---

## 5. 배포 후 확인

- **챗봇 화면**: `https://배포URL/`  
- **API 문서**: `https://배포URL/docs`  
- **헬스 체크**: `https://배포URL/health` → `{"status":"ok"}` 이면 정상

---

## 6. 문제 해결

| 증상 | 확인 사항 |
|------|-----------|
| 첫 로딩이 느림 | Render 무료 플랜 슬립 → 30초~1분 후 새로고침 |
| 뉴스 검색만 안 됨 | CORS 프록시/네트워크 제한 가능성, 브라우저·네트워크 변경 후 재시도 |
| 제미나이 답변 안 됨 | 배포 사이트 Environment에 `GOOGLE_API_KEY` 설정 여부 확인 |
| 502 Bad Gateway | 로그에서 오류 메시지 확인 (Render: Logs, Railway: Deployments → View Logs) |

이 가이드대로 진행하면 챗봇을 웹으로 배포할 수 있습니다.

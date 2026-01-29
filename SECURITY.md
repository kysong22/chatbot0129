# API 키 보안 (API Key Security)

## 원칙

- **API 키는 코드나 저장소에 포함하지 않습니다.**
- API 키는 **환경 변수**로만 설정하고, 서버(백엔드)에서만 읽습니다.

## 설정 방법

### Vercel

1. Vercel Dashboard → 프로젝트 선택 → **Settings** → **Environment Variables**
2. **Add New** → Name: `GOOGLE_API_KEY`, Value: (발급받은 API 키)
3. Environment: Production (및 Preview 필요 시 선택)
4. 저장 후 재배포

### 기타 (Render, Railway, Docker 등)

- 각 플랫폼의 **Environment Variables** 설정 화면에서 `GOOGLE_API_KEY` 추가
- 로컬: 프로젝트 루트에 `.env` 파일 생성 후 `GOOGLE_API_KEY=...` (`.env`는 `.gitignore`에 있음)

## 코드에서의 처리

- **백엔드**: `os.environ.get("GOOGLE_API_KEY")` 로만 읽음. 요청 본문/쿼리/헤더에서 키를 받지 않음.
- **프론트엔드**: API 키를 전혀 사용하지 않음. Gemini 호출은 모두 백엔드 `/api/gemini/chat` 를 통해 이루어짐.
- **오류 메시지**: API 키나 Bearer 토큰이 노출되지 않도록 `_sanitize_error_message` 로 필터링 후 클라이언트에 반환.

## 유출 시 조치

- API 키가 코드/저장소에 커밋된 경우: 해당 키를 Google AI Studio에서 **즉시 비활성화** 후 새 키 발급.
- 새 키는 환경 변수에만 설정하고, 이전 키는 사용하지 않음.

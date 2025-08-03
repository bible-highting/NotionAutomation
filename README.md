# Notion Todo Mover

Notion API를 사용하여 할 일 관리를 자동화하는 Python 도구입니다.

## 🚀 주요 기능

- **할 일 이월**: 전날 완료되지 않은 할 일을 다음 날로 자동 이동
- **기획 블록 아카이브**: [기획] 태그가 붙은 블록들을 보물상자 페이지로 자동 아카이브
- **통합 도구**: 위의 두 기능을 한 번에 실행하는 통합 스크립트

## 📋 요구사항

- Python 3.7 이상
- Notion API 키
- Notion 데이터베이스 ID

## 🛠️ 설치 방법

### 1. 저장소 클론
```bash
git clone https://github.com/[your-username]/notionTodoMover.git
cd notionTodoMover
```

### 2. 가상환경 생성 및 활성화
```bash
# 가상환경 생성
python3 -m venv venv

# 가상환경 활성화
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate
```

### 3. 의존성 설치
```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정
`.env` 파일을 생성하고 다음 내용을 추가하세요:

```env
NOTION_API_KEY=your_notion_api_key_here
NOTION_DB_ID=your_notion_database_id_here
```

## 🔧 설정 방법

### Notion API 키 얻기
1. [Notion Developers](https://developers.notion.com/) 페이지 방문
2. "New integration" 클릭
3. 통합 이름 입력 (예: "Todo Mover")
4. Submit 클릭
5. Internal Integration Token 복사

### 데이터베이스 ID 찾기
1. Notion에서 해당 데이터베이스 페이지 열기
2. URL에서 데이터베이스 ID 복사
   - URL 형식: `https://www.notion.so/[workspace]/[database-id]?v=...`
   - `[database-id]` 부분이 데이터베이스 ID입니다

### 데이터베이스 권한 설정
1. Notion 데이터베이스 페이지에서 "..." 메뉴 클릭
2. "Add connections" 선택
3. 위에서 만든 통합을 추가

## 📖 사용 방법

### 1. 통합 도구 실행 (권장)
```bash
# macOS/Linux:
./run_notion_tools.command

# Windows:
python combined_notion_tools.py
```

### 2. 개별 도구 실행

#### 할 일 이월 도구
```bash
python todoMover.py
```

#### 기획 블록 아카이브 도구
```bash
python planning_archive.py
```

## 🔄 실행 과정

### 통합 도구 (`combined_notion_tools.py`)
1. 최근 페이지에서 완료되지 않은 할 일 찾기
2. 다음 날 페이지 생성 (없는 경우)
3. 완료되지 않은 할 일을 다음 날로 이동
4. [기획] 태그가 붙은 블록들을 보물상자로 아카이브

### 할 일 이월 도구 (`todoMover.py`)
- 전날 완료되지 않은 할 일을 다음 날로 이동

### 기획 아카이브 도구 (`planning_archive.py`)
- [기획] 태그가 붙은 블록들을 보물상자 페이지로 이동

## 📁 파일 구조

```
notionTodoMover/
├── README.md                 # 이 파일
├── requirements.txt          # Python 의존성
├── .env.example             # 환경 변수 예시
├── combined_notion_tools.py # 통합 도구
├── todoMover.py            # 할 일 이월 도구
├── planning_archive.py     # 기획 아카이브 도구
└── run_notion_tools.command # 실행 스크립트 (macOS)
```

## ⚠️ 주의사항

- `.env` 파일은 절대 GitHub에 올리지 마세요 (개인 정보 포함)
- Notion API 키는 안전하게 보관하세요
- 데이터베이스 구조가 예상과 다르면 오류가 발생할 수 있습니다

## 🐛 문제 해결

### "NOTION_API_KEY가 설정되지 않았습니다" 오류
- `.env` 파일이 올바른 위치에 있는지 확인
- API 키가 정확히 입력되었는지 확인

### "Notion API 연결 실패" 오류
- 인터넷 연결 확인
- API 키가 유효한지 확인
- 데이터베이스에 대한 권한이 있는지 확인

### "페이지 검색 중 오류 발생" 오류
- 데이터베이스 ID가 올바른지 확인
- 데이터베이스에 대한 접근 권한이 있는지 확인

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 📞 지원

문제가 있거나 질문이 있으시면 GitHub Issues를 통해 문의해주세요. 
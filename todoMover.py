from notion_client import Client
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import sys

load_dotenv()

# 환경 변수 검증
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DB_ID = os.getenv("NOTION_DB_ID")

if not NOTION_API_KEY:
    print("❌ NOTION_API_KEY가 설정되지 않았습니다. .env 파일을 확인해주세요.")
    sys.exit(1)

if not NOTION_DB_ID:
    print("❌ NOTION_DB_ID가 설정되지 않았습니다. .env 파일을 확인해주세요.")
    sys.exit(1)

try:
    notion = Client(auth=NOTION_API_KEY)
    print("✅ Notion API 연결 성공")
except Exception as e:
    print(f"❌ Notion API 연결 실패: {e}")
    sys.exit(1)

# 날짜 포맷
def get_date_string(offset=0):
    return (datetime.now() + timedelta(days=offset)).strftime("%Y-%m-%d")

# 1. 페이지 검색
def find_page_by_title(title):
    try:
        # 데이터베이스에서 직접 검색
        pages = notion.databases.query(database_id=NOTION_DB_ID)
        
        for page in pages['results']:
            properties = page.get('properties', {})
            if '날짜' in properties:
                date_prop = properties['날짜']
                if date_prop.get('type') == 'title':
                    title_array = date_prop.get('title', [])
                    if title_array:
                        page_title = title_array[0].get('plain_text', '')
                        if page_title == title:
                            return page['id']
        
        return None
    except Exception as e:
        print(f"❌ 페이지 검색 중 오류 발생: {e}")
        return None

# 가장 최근 페이지 찾기
def find_latest_page():
    try:
        pages = notion.databases.query(database_id=NOTION_DB_ID)
        
        if not pages['results']:
            return None, None
            
        # 첫 번째 페이지가 가장 최근 페이지 (Notion은 최신순으로 정렬)
        latest_page = pages['results'][0]
        properties = latest_page.get('properties', {})
        
        if '날짜' in properties:
            date_prop = properties['날짜']
            if date_prop.get('type') == 'title':
                title_array = date_prop.get('title', [])
                if title_array:
                    page_title = title_array[0].get('plain_text', '')
                    return latest_page['id'], page_title
        
        return None, None
    except Exception as e:
        print(f"❌ 최근 페이지 검색 중 오류 발생: {e}")
        return None, None

# 2. 블록에서 체크 안 된 항목 찾기
def get_unchecked_todos(page_id):
    try:
        blocks = notion.blocks.children.list(page_id)["results"]
        unchecked_todos = []
        
        for block in blocks:
            if block["type"] == "to_do" and not block["to_do"]["checked"]:
                # rich_text에서 텍스트 추출
                rich_text = block["to_do"].get("rich_text", [])
                if rich_text:
                    text_content = rich_text[0].get("plain_text", "")
                    unchecked_todos.append({
                        "id": block["id"],
                        "text": text_content,
                        "checked": False
                    })
        
        return unchecked_todos
    except Exception as e:
        print(f"❌ 체크되지 않은 항목 검색 중 오류 발생: {e}")
        return []

# 3. 새 페이지가 없으면 생성
def create_page(title, parent_db_id):
    try:
        page_id = notion.pages.create(
            parent={"database_id": parent_db_id},
            properties={"title": {"title": [{"text": {"content": title}}]}},
        )["id"]
        print(f"✅ 새 페이지 생성 완료: {title}")
        return page_id
    except Exception as e:
        print(f"❌ 페이지 생성 중 오류 발생: {e}")
        return None

# 4. 체크리스트 붙여넣기
def append_todos(page_id, todos):
    try:
        for todo in todos:
            notion.blocks.children.append(
                block_id=page_id,
                children=[
                    {
                        "object": "block",
                        "type": "to_do",
                        "to_do": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": todo["text"]
                                    }
                                }
                            ],
                            "checked": False
                        }
                    }
                ]
            )
        return True
    except Exception as e:
        print(f"❌ 체크리스트 추가 중 오류 발생: {e}")
        return False

# 🌀 실행
def rollover_unfinished_tasks():
    yesterday = get_date_string(-1)
    today = get_date_string(0)
    
    print(f"📅 어제: {yesterday}")
    print(f"📅 오늘: {today}")

    yesterday_page_id = find_page_by_title(yesterday)

    if not yesterday_page_id:
        print("❌ 어제 페이지를 찾을 수 없습니다.")
        print("🔍 가장 최근 페이지에서 체크되지 않은 항목을 찾아보겠습니다...")
        
        latest_page_id, latest_page_title = find_latest_page()
        
        if not latest_page_id:
            print("❌ 최근 페이지도 찾을 수 없습니다.")
            return
            
        print(f"📋 최근 페이지 '{latest_page_title}'에서 체크되지 않은 항목을 확인합니다.")
        yesterday_page_id = latest_page_id
    else:
        print(f"✅ 어제 페이지 '{yesterday}'를 찾았습니다.")

    todos = get_unchecked_todos(yesterday_page_id)
    print(f"📋 체크되지 않은 항목 {len(todos)}개 발견")

    if not todos:
        print("✅ 모든 항목이 완료되었습니다!")
        return

    today_page_id = find_page_by_title(today)

    if not today_page_id:
        print("📝 오늘 페이지가 없어 새로 만듭니다.")
        today_page_id = create_page(today, NOTION_DB_ID)
        
        if not today_page_id:
            print("❌ 오늘 페이지 생성에 실패했습니다.")
            return
        
        # 새로 생성된 페이지에 항목들 추가
        if append_todos(today_page_id, todos):
            print(f"✅ {len(todos)}개의 체크 안 된 항목을 오늘 페이지로 복사 완료!")
        else:
            print("❌ 항목 복사 중 오류가 발생했습니다.")
    else:
        print(f"✅ 오늘 페이지 '{today}'가 이미 존재합니다.")
        
        # 오늘 페이지의 기존 항목들 확인
        existing_todos = get_unchecked_todos(today_page_id)
        print(f"📋 오늘 페이지에 이미 {len(existing_todos)}개의 항목이 있습니다.")
        
        # 중복 방지를 위해 기존 항목들과 비교
        existing_texts = [todo['text'] for todo in existing_todos]
        new_todos = [todo for todo in todos if todo['text'] not in existing_texts]
        
        if new_todos:
            print(f"📝 {len(new_todos)}개의 새로운 항목을 추가합니다.")
            if append_todos(today_page_id, new_todos):
                print(f"✅ {len(new_todos)}개의 새로운 항목을 오늘 페이지에 추가 완료!")
            else:
                print("❌ 새로운 항목 추가 중 오류가 발생했습니다.")
        else:
            print("✅ 모든 항목이 이미 오늘 페이지에 있습니다.")

# 🔁 실행
if __name__ == "__main__":
    print("🚀 Notion Todo Mover 시작...")
    rollover_unfinished_tasks()
    print("🏁 작업 완료!")

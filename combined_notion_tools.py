from notion_client import Client
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import sys

load_dotenv()

# 환경 변수 검증
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DB_ID = os.getenv("NOTION_DB_ID")
PLANNING_TREASURE_PAGE_ID = "244fda627a1a8024860ef79f0512aec1"  # 기획 보물상자 페이지 ID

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

# 3. 블록에서 [기획]으로 시작하는 항목 찾기
def get_planning_blocks(page_id):
    try:
        blocks = notion.blocks.children.list(page_id)["results"]
        planning_blocks = []
        
        for block in blocks:
            block_type = block.get("type", "")
            
            # 텍스트 내용 추출 함수
            def extract_text_from_rich_text(rich_text):
                if not rich_text:
                    return ""
                text_parts = []
                for text_item in rich_text:
                    if text_item.get("type") == "text":
                        text_parts.append(text_item.get("text", {}).get("content", ""))
                return "".join(text_parts)
            
            # 블록 타입별로 텍스트 추출
            text_content = ""
            if block_type == "paragraph":
                rich_text = block.get("paragraph", {}).get("rich_text", [])
                text_content = extract_text_from_rich_text(rich_text)
            elif block_type == "bulleted_list_item":
                rich_text = block.get("bulleted_list_item", {}).get("rich_text", [])
                text_content = extract_text_from_rich_text(rich_text)
            elif block_type == "numbered_list_item":
                rich_text = block.get("numbered_list_item", {}).get("rich_text", [])
                text_content = extract_text_from_rich_text(rich_text)
            elif block_type == "to_do":
                rich_text = block.get("to_do", {}).get("rich_text", [])
                text_content = extract_text_from_rich_text(rich_text)
            elif block_type == "toggle":
                rich_text = block.get("toggle", {}).get("rich_text", [])
                text_content = extract_text_from_rich_text(rich_text)
            elif block_type == "quote":
                rich_text = block.get("quote", {}).get("rich_text", [])
                text_content = extract_text_from_rich_text(rich_text)
            elif block_type == "callout":
                rich_text = block.get("callout", {}).get("rich_text", [])
                text_content = extract_text_from_rich_text(rich_text)
            
            # [기획]으로 시작하는지 확인
            if text_content.strip().startswith("[기획]"):
                planning_blocks.append({
                    "id": block["id"],
                    "type": block_type,
                    "text": text_content,
                    "block": block
                })
        
        return planning_blocks
    except Exception as e:
        print(f"❌ 기획 블록 검색 중 오류 발생: {e}")
        return []

# 4. 새 페이지 생성
def create_page(title, parent_db_id):
    try:
        new_page = notion.pages.create(
            parent={"database_id": parent_db_id},
            properties={
                "날짜": {
                    "title": [
                        {
                            "text": {
                                "content": title
                            }
                        }
                    ]
                }
            }
        )
        return new_page["id"]
    except Exception as e:
        print(f"❌ 페이지 생성 중 오류 발생: {e}")
        return None

# 5. 체크리스트 추가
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

# 6. 기획 블록 복사
def copy_planning_blocks(page_id, planning_blocks):
    try:
        for block in planning_blocks:
            block_type = block['type']
            original_block = block['block']
            
            # 새로운 블록 생성
            new_block = {
                "object": "block",
                "type": block_type
            }
            
            # 블록 타입별로 내용 복사
            if block_type == "paragraph":
                new_block["paragraph"] = original_block["paragraph"]
            elif block_type == "bulleted_list_item":
                new_block["bulleted_list_item"] = original_block["bulleted_list_item"]
            elif block_type == "numbered_list_item":
                new_block["numbered_list_item"] = original_block["numbered_list_item"]
            elif block_type == "to_do":
                new_block["to_do"] = original_block["to_do"]
            elif block_type == "toggle":
                new_block["toggle"] = original_block["toggle"]
            elif block_type == "quote":
                new_block["quote"] = original_block["quote"]
            elif block_type == "callout":
                new_block["callout"] = original_block["callout"]
            
            # 블록 추가
            try:
                notion.blocks.children.append(
                    block_id=page_id,
                    children=[new_block]
                )
                print(f"✅ 블록 추가 성공: {block_type}")
            except Exception as block_error:
                print(f"❌ 블록 추가 실패 ({block_type}): {block_error}")
                # 더 간단한 방법으로 시도
                try:
                    simple_block = {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {
                                        "content": block['text']
                                    }
                                }
                            ]
                        }
                    }
                    notion.blocks.children.append(
                        block_id=page_id,
                        children=[simple_block]
                    )
                    print(f"✅ 간단한 블록으로 추가 성공")
                except Exception as simple_error:
                    print(f"❌ 간단한 블록 추가도 실패: {simple_error}")
        
        return True
    except Exception as e:
        print(f"❌ 기획 블록 복사 중 오류 발생: {e}")
        return False

# 7. 기획 블록을 보물상자에 아카이브
def archive_planning_blocks_to_treasure(planning_blocks):
    if not planning_blocks:
        print("✅ 기획 블록이 없습니다!")
        return
    
    print(f"📦 기획 보물상자 페이지에 블록들을 추가합니다...")
    
    # 기획 보물상자 페이지의 기존 기획 블록들 확인
    existing_planning_blocks = get_planning_blocks(PLANNING_TREASURE_PAGE_ID)
    print(f"📋 기획 보물상자에 이미 {len(existing_planning_blocks)}개의 기획 블록이 있습니다.")
    
    # 중복 방지를 위해 기존 블록들과 비교
    existing_texts = [block['text'] for block in existing_planning_blocks]
    new_planning_blocks = [block for block in planning_blocks if block['text'] not in existing_texts]
    
    if new_planning_blocks:
        print(f"📝 {len(new_planning_blocks)}개의 새로운 기획 블록을 기획 보물상자에 추가합니다.")
        if copy_planning_blocks(PLANNING_TREASURE_PAGE_ID, new_planning_blocks):
            print(f"✅ {len(new_planning_blocks)}개의 새로운 기획 블록을 기획 보물상자에 추가 완료!")
        else:
            print("❌ 새로운 기획 블록 추가 중 오류가 발생했습니다.")
    else:
        print("✅ 모든 기획 블록이 이미 기획 보물상자에 있습니다.")

# 🌀 통합 실행 함수
def run_combined_notion_tools():
    yesterday = get_date_string(-1)
    today = get_date_string(0)
    
    print(f"📅 어제: {yesterday}")
    print(f"📅 오늘: {today}")

    # 1. 직전 페이지 찾기
    yesterday_page_id = find_page_by_title(yesterday)

    if not yesterday_page_id:
        print("❌ 어제 페이지를 찾을 수 없습니다.")
        print("🔍 가장 최근 페이지에서 정보를 찾아보겠습니다...")
        
        latest_page_id, latest_page_title = find_latest_page()
        
        if not latest_page_id:
            print("❌ 최근 페이지도 찾을 수 없습니다.")
            return
            
        print(f"📋 최근 페이지 '{latest_page_title}'에서 정보를 확인합니다.")
        yesterday_page_id = latest_page_id
    else:
        print(f"✅ 어제 페이지 '{yesterday}'를 찾았습니다.")

    # 2. 직전 페이지에서 todo 정보 확인
    print("\n📋 1. 직전 페이지의 todo 정보 확인 중...")
    todos = get_unchecked_todos(yesterday_page_id)
    print(f"📋 체크되지 않은 항목 {len(todos)}개 발견")

    # 3. 직전 페이지에서 [기획] 정보 확인
    print("\n📦 2. 직전 페이지의 [기획] 정보 확인 중...")
    planning_blocks = get_planning_blocks(yesterday_page_id)
    print(f"📋 [기획] 블록 {len(planning_blocks)}개 발견")
    
    # 발견된 블록들 출력
    for i, block in enumerate(planning_blocks, 1):
        print(f"  {i}. [{block['type']}] {block['text'][:100]}...")

    # 4. 오늘 페이지 생성 및 정보 추가
    print("\n📝 3. 오늘 페이지 생성 및 정보 추가 중...")
    today_page_id = find_page_by_title(today)

    if not today_page_id:
        print("📝 오늘 페이지가 없어 새로 만듭니다.")
        today_page_id = create_page(today, NOTION_DB_ID)
        
        if not today_page_id:
            print("❌ 오늘 페이지 생성에 실패했습니다.")
            return
    else:
        print(f"✅ 오늘 페이지 '{today}'가 이미 존재합니다.")

    # 5. todo 정보 추가
    if todos:
        print(f"📝 {len(todos)}개의 체크 안 된 항목을 오늘 페이지에 추가합니다.")
        if append_todos(today_page_id, todos):
            print(f"✅ {len(todos)}개의 체크 안 된 항목을 오늘 페이지에 추가 완료!")
        else:
            print("❌ 항목 추가 중 오류가 발생했습니다.")
    else:
        print("✅ 모든 항목이 완료되었습니다!")

    # 6. 기획 블록을 보물상자에 아카이브
    print("\n📦 4. 기획 블록을 보물상자에 아카이브 중...")
    archive_planning_blocks_to_treasure(planning_blocks)

# 🔁 실행
if __name__ == "__main__":
    print("🚀 Notion 통합 도구 시작...")
    run_combined_notion_tools()
    print("🏁 작업 완료!") 
#!/bin/bash

# 스크립트가 있는 디렉토리로 이동
cd "$(dirname "$0")"

# 가상환경 활성화 (있는 경우)
if [ -d "../venv" ]; then
    echo "🔧 가상환경을 활성화합니다..."
    source ../venv/bin/activate
fi

echo "🚀 Notion 통합 도구를 실행합니다..."
echo "=================================="

# 통합 스크립트 실행
echo "📋 통합 Notion 도구 실행 중..."
python3 combined_notion_tools.py

echo ""
echo "=================================="
echo "✅ 모든 작업이 완료되었습니다!"
echo "아무 키나 누르면 창이 닫힙니다..."

# 사용자 입력 대기
read -n 1 -s 
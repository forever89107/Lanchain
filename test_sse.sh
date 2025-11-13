#!/bin/bash
# SSE API 測試腳本

set -e

echo "=========================================="
echo "  SSE API 測試腳本"
echo "=========================================="
echo ""

# 檢查服務是否運行
echo "🔍 檢查服務狀態..."
if ! curl -s http://localhost:8080/ > /dev/null 2>&1; then
    echo "❌ 錯誤: 服務未運行在 http://localhost:8080"
    echo "   請先運行: python main.py"
    exit 1
fi
echo "✅ 服務運行中"
echo ""

# 測試問題
QUESTION="什麼是Neo4J"
echo "📝 測試問題: $QUESTION"
echo ""

# 測試 1: 保存原始 SSE 到文件
echo "📥 測試 1: 保存 SSE 串流到文件..."
curl -N --get --data-urlencode "q=${QUESTION}" "http://localhost:8080/api/chat/stream" > sse_test.log 2>/dev/null
echo "✅ 已保存到 sse_test.log"
echo ""

# 測試 2: 解析為純文字
echo "📄 測試 2: 解析為純文字 (--to-text)"
echo "----------------------------------------"
python sse_parse.py --to-text sse_test.log
echo ""
echo "----------------------------------------"
echo ""

# 測試 3: 解析為 JSON
echo "📊 測試 3: 解析為 JSON (--to-json)"
echo "----------------------------------------"
python sse_parse.py --to-json sse_test.log
echo ""
echo "----------------------------------------"
echo ""

# 測試 4: 只顯示 delta 事件
echo "🔍 測試 4: 過濾 delta 事件"
echo "----------------------------------------"
python sse_parse.py --to-text sse_test.log --filter-event delta
echo ""
echo "----------------------------------------"
echo ""

# 測試 5: 直接用管道（不保存文件）
echo "🚀 測試 5: 直接用管道處理"
echo "----------------------------------------"
curl -N --get --data-urlencode "q=什麼是Neo4J" "http://localhost:8080/api/chat/stream" 2>/dev/null | python sse_parse.py --to-text
echo ""
echo "----------------------------------------"
echo ""

# 清理
echo "🧹 清理測試文件..."
rm -f sse_test.log
echo "✅ 已刪除 sse_test.log"
echo ""

echo "=========================================="
echo "  ✅ 所有測試完成！"
echo "=========================================="

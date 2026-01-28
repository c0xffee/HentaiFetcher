import json

with open('eagle_migration_analysis.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print('=== 📊 分析摘要 ===')
print(json.dumps(data['summary'], indent=2, ensure_ascii=False))

print('\n=== 📋 遷移計畫統計 ===')
plan = data['migration_plan']
print(f'需遷移項目總數: {len(plan)} 個')

has_backup = sum(1 for p in plan if p['has_imported_backup'])
print(f'有 imported/ 備份: {has_backup} 個')

has_downloader = sum(1 for p in plan if p['downloaded_by'])
print(f'有下載者資訊: {has_downloader} 個')

no_downloader = sum(1 for p in plan if not p['downloaded_by'])
print(f'無下載者資訊: {no_downloader} 個')

print('\n=== 📝 範例項目（前 3 個）===')
for i, p in enumerate(plan[:3]):
    print(f'\n項目 {i+1}:')
    print(f'  nhentai ID: {p["nhentai_id"]}')
    print(f'  Eagle Item ID: {p["eagle_item_id"]}')
    print(f'  有 imported 備份: {"✅" if p["has_imported_backup"] else "❌"}')
    if p['downloaded_by']:
        print(f'  下載者: {p["downloaded_by"]["username"]} (ID: {p["downloaded_by"]["user_id"]})')
    else:
        print(f'  下載者: ❌ 無（將設為預設）')

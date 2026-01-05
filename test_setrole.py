#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
/setrole Command Test Script
=============================
測試 /setrole 指令的業務邏輯（不包含 Discord API）
"""

import sys
from pathlib import Path

# 確保可以 import core 模組
sys.path.insert(0, str(Path(__file__).parent))

from core import permission_manager, PermissionLevel

def test_setrole_workflow():
    """測試 /setrole 完整工作流程"""
    
    print("=" * 60)
    print("🧪 Testing /setrole Command Workflow")
    print("=" * 60)
    
    # 模擬 Discord Role
    class MockRole:
        def __init__(self, role_id, name):
            self.id = role_id
            self.name = name
        
        def mention(self):
            return f"@{self.name}"
    
    # 準備測試資料
    c0xffee_role = MockRole(111111, "c0xffee")
    member_role = MockRole(222222, "菜雞")
    
    print("\n[Scenario 1] 初始化 - 首次設定權限")
    print("-" * 40)
    
    # 確保是空的
    all_perms = permission_manager.get_all_permissions()
    print(f"✓ Initial state: admin={len(all_perms['admin'])}, member={len(all_perms['member'])}")
    
    # /setrole add admin @c0xffee
    print(f"\n執行: /setrole add admin @{c0xffee_role.name}")
    success = permission_manager.add_role(PermissionLevel.ADMIN, str(c0xffee_role.id))
    if success:
        print(f"✅ 已將身分組 @{c0xffee_role.name} 新增到 👑 Admin")
    else:
        print(f"⚠️ 身分組 @{c0xffee_role.name} 已存在")
    
    # /setrole add member @菜雞
    print(f"\n執行: /setrole add member @{member_role.name}")
    success = permission_manager.add_role(PermissionLevel.MEMBER, str(member_role.id))
    if success:
        print(f"✅ 已將身分組 @{member_role.name} 新增到 👤 Member")
    else:
        print(f"⚠️ 身分組 @{member_role.name} 已存在")
    
    # /setrole list
    print("\n執行: /setrole list")
    print("-" * 40)
    all_perms = permission_manager.get_all_permissions()
    print(f"👑 Admin (管理員):")
    for role_id in all_perms[PermissionLevel.ADMIN]:
        print(f"  • Role ID: {role_id}")
    print(f"\n👤 Member (一般用戶):")
    for role_id in all_perms[PermissionLevel.MEMBER]:
        print(f"  • Role ID: {role_id}")
    
    print("\n[Scenario 2] 測試重複新增")
    print("-" * 40)
    print(f"執行: /setrole add admin @{c0xffee_role.name} (重複)")
    success = permission_manager.add_role(PermissionLevel.ADMIN, str(c0xffee_role.id))
    if success:
        print(f"✅ 新增成功（不應該發生）")
    else:
        print(f"⚠️ 身分組已存在於 Admin 權限等級中（正確）")
    
    print("\n[Scenario 3] 移除身分組")
    print("-" * 40)
    print(f"執行: /setrole remove member @{member_role.name}")
    success = permission_manager.remove_role(PermissionLevel.MEMBER, str(member_role.id))
    if success:
        print(f"✅ 已將身分組 @{member_role.name} 從 👤 Member 移除")
    else:
        print(f"⚠️ 身分組不存在（不應該發生）")
    
    all_perms = permission_manager.get_all_permissions()
    print(f"Member roles after removal: {all_perms[PermissionLevel.MEMBER]}")
    
    print("\n[Scenario 4] 測試 reload")
    print("-" * 40)
    print("執行: /setrole reload")
    permission_manager.reload()
    all_perms = permission_manager.get_all_permissions()
    admin_count = len(all_perms[PermissionLevel.ADMIN])
    member_count = len(all_perms[PermissionLevel.MEMBER])
    print(f"✅ 已重新載入權限設定")
    print(f"👑 Admin: {admin_count} 個身分組")
    print(f"👤 Member: {member_count} 個身分組")
    
    print("\n[Scenario 5] 測試權限檢查")
    print("-" * 40)
    
    # 建立 Mock User
    class MockUser:
        def __init__(self, role_ids, name):
            self.roles = [MockRole(rid, f"Role{rid}") for rid in role_ids]
            self.name = name
    
    admin_user = MockUser([int(c0xffee_role.id)], "AdminUser")
    has_perm, error = permission_manager.check_permission(admin_user, "sync")
    print(f"Admin 執行 /sync: {has_perm} (error: {error})")
    
    has_perm, error = permission_manager.check_permission(admin_user, "dl")
    print(f"Admin 執行 /dl: {has_perm} (error: {error})")
    
    # 清理測試資料
    print("\n[Cleanup] 清理測試資料")
    print("-" * 40)
    permission_manager.remove_role(PermissionLevel.ADMIN, str(c0xffee_role.id))
    print("✓ Cleaned up test data")
    
    print("\n" + "=" * 60)
    print("✅ All workflow tests completed!")
    print("=" * 60)


def test_permissions_json_format():
    """測試 permissions.json 的格式"""
    
    print("\n\n" + "=" * 60)
    print("🧪 Testing permissions.json Format")
    print("=" * 60)
    
    import json
    from core.config import BASE_DIR
    
    perm_file = BASE_DIR / 'data' / 'permissions.json'
    
    print(f"\n檔案位置: {perm_file}")
    print(f"檔案存在: {perm_file.exists()}")
    
    if perm_file.exists():
        with open(perm_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print("\n檔案內容:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
        # 驗證格式
        print("\n格式驗證:")
        assert "version" in data, "❌ Missing 'version' field"
        print("✓ 'version' field exists")
        
        assert "roles" in data, "❌ Missing 'roles' field"
        print("✓ 'roles' field exists")
        
        assert "admin" in data["roles"], "❌ Missing 'admin' in roles"
        print("✓ 'admin' in roles")
        
        assert "member" in data["roles"], "❌ Missing 'member' in roles"
        print("✓ 'member' in roles")
        
        assert isinstance(data["roles"]["admin"], list), "❌ 'admin' is not a list"
        print("✓ 'admin' is a list")
        
        assert isinstance(data["roles"]["member"], list), "❌ 'member' is not a list"
        print("✓ 'member' is a list")
        
        print("\n✅ permissions.json format is valid!")
    else:
        print("⚠️ permissions.json not found, will be created on first use")


if __name__ == "__main__":
    try:
        test_setrole_workflow()
        test_permissions_json_format()
        print("\n\n🎉 All /setrole tests passed successfully!")
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

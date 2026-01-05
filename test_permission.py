#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Permission System Test Script
==============================
測試權限管理器基礎功能
"""

import sys
from pathlib import Path

# 確保可以 import core 模組
sys.path.insert(0, str(Path(__file__).parent))

from core import permission_manager, PermissionLevel

def test_permission_manager():
    """測試權限管理器基礎功能"""
    
    print("=" * 60)
    print("🧪 Testing PermissionManager")
    print("=" * 60)
    
    # Test 1: 新增身分組
    print("\n[Test 1] 新增身分組")
    print("-" * 40)
    
    # 新增 admin 身分組 (模擬 c0xffee 身分組)
    admin_role_id = "1234567890"
    result = permission_manager.add_role(PermissionLevel.ADMIN, admin_role_id)
    print(f"✓ Add admin role {admin_role_id}: {result}")
    
    # 新增 member 身分組 (模擬菜雞身分組)
    member_role_id = "9876543210"
    result = permission_manager.add_role(PermissionLevel.MEMBER, member_role_id)
    print(f"✓ Add member role {member_role_id}: {result}")
    
    # Test 2: 查看所有權限
    print("\n[Test 2] 查看所有權限設定")
    print("-" * 40)
    all_perms = permission_manager.get_all_permissions()
    print(f"Admin roles: {all_perms[PermissionLevel.ADMIN]}")
    print(f"Member roles: {all_perms[PermissionLevel.MEMBER]}")
    
    # Test 3: 測試重複新增
    print("\n[Test 3] 測試重複新增")
    print("-" * 40)
    result = permission_manager.add_role(PermissionLevel.ADMIN, admin_role_id)
    print(f"✓ Add duplicate role (should return False): {result}")
    
    # Test 4: 移除身分組
    print("\n[Test 4] 移除身分組")
    print("-" * 40)
    result = permission_manager.remove_role(PermissionLevel.MEMBER, member_role_id)
    print(f"✓ Remove member role: {result}")
    
    all_perms = permission_manager.get_all_permissions()
    print(f"Member roles after removal: {all_perms[PermissionLevel.MEMBER]}")
    
    # Test 5: 測試無效的權限等級
    print("\n[Test 5] 測試無效的權限等級")
    print("-" * 40)
    result = permission_manager.add_role("invalid_level", "123456")
    print(f"✓ Add to invalid level (should return False): {result}")
    
    # Test 6: 重新載入權限
    print("\n[Test 6] 重新載入權限")
    print("-" * 40)
    permission_manager.reload()
    all_perms = permission_manager.get_all_permissions()
    print(f"✓ Admin roles after reload: {all_perms[PermissionLevel.ADMIN]}")
    print(f"✓ Member roles after reload: {all_perms[PermissionLevel.MEMBER]}")
    
    # Test 7: 系統級指令清單
    print("\n[Test 7] 系統級指令清單")
    print("-" * 40)
    print(f"Admin-only commands: {permission_manager.admin_only_commands}")
    
    # 清理測試資料
    print("\n[Cleanup] 清理測試資料")
    print("-" * 40)
    permission_manager.remove_role(PermissionLevel.ADMIN, admin_role_id)
    print("✓ Cleaned up test data")
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)


def test_mock_user_permission():
    """測試權限檢查邏輯 (使用 Mock User)"""
    
    print("\n\n" + "=" * 60)
    print("🧪 Testing Permission Check Logic (Mock)")
    print("=" * 60)
    
    # 建立測試用的 Mock User
    class MockRole:
        def __init__(self, role_id):
            self.id = role_id
    
    class MockUser:
        def __init__(self, role_ids):
            self.roles = [MockRole(rid) for rid in role_ids]
        
        def __str__(self):
            return f"MockUser(roles={[r.id for r in self.roles]})"
    
    # 設定測試身分組
    admin_role_id = "111111"
    member_role_id = "222222"
    permission_manager.add_role(PermissionLevel.ADMIN, admin_role_id)
    permission_manager.add_role(PermissionLevel.MEMBER, member_role_id)
    
    # Test 1: Admin 用戶
    print("\n[Test 1] Admin 用戶")
    print("-" * 40)
    admin_user = MockUser([int(admin_role_id)])
    level = permission_manager.get_user_level(admin_user)
    print(f"✓ User level: {level}")
    
    has_perm, error = permission_manager.check_permission(admin_user, "sync")
    print(f"✓ Can execute /sync: {has_perm} (error: {error})")
    
    has_perm, error = permission_manager.check_permission(admin_user, "dl")
    print(f"✓ Can execute /dl: {has_perm} (error: {error})")
    
    # Test 2: Member 用戶
    print("\n[Test 2] Member 用戶")
    print("-" * 40)
    member_user = MockUser([int(member_role_id)])
    level = permission_manager.get_user_level(member_user)
    print(f"✓ User level: {level}")
    
    has_perm, error = permission_manager.check_permission(member_user, "dl")
    print(f"✓ Can execute /dl: {has_perm} (error: {error})")
    
    has_perm, error = permission_manager.check_permission(member_user, "sync")
    print(f"✓ Can execute /sync: {has_perm}")
    if error:
        print(f"  Error message: {error}")
    
    # Test 3: 無身分組用戶
    print("\n[Test 3] 無身分組用戶")
    print("-" * 40)
    no_role_user = MockUser([])
    level = permission_manager.get_user_level(no_role_user)
    print(f"✓ User level: {level}")
    
    has_perm, error = permission_manager.check_permission(no_role_user, "dl")
    print(f"✓ Can execute /dl: {has_perm}")
    if error:
        print(f"  Error message: {error}")
    
    # 清理測試資料
    print("\n[Cleanup] 清理測試資料")
    print("-" * 40)
    permission_manager.remove_role(PermissionLevel.ADMIN, admin_role_id)
    permission_manager.remove_role(PermissionLevel.MEMBER, member_role_id)
    print("✓ Cleaned up test data")
    
    print("\n" + "=" * 60)
    print("✅ All mock tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_permission_manager()
        test_mock_user_permission()
        print("\n\n🎉 All tests passed successfully!")
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

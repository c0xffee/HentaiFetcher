#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HentaiFetcher Permission Manager
=================================
階層式權限管理系統，支援動態身分組設定
"""

import json
import discord
from pathlib import Path
from typing import List, Dict, Set, Optional, Callable
from functools import wraps
from .config import BASE_DIR, logger

# ==================== 權限設定檔案路徑 ====================
PERMISSION_FILE = BASE_DIR / 'data' / 'permissions.json'

# ==================== 權限等級定義 ====================
class PermissionLevel:
    """權限等級常數"""
    ADMIN = "admin"
    MEMBER = "member"
    
    ALL_LEVELS = [ADMIN, MEMBER]


# ==================== 權限管理器 (單例模式) ====================
class PermissionManager:
    """
    權限管理器 - 單例模式
    
    負責：
    - 載入與儲存權限設定
    - 檢查用戶權限
    - 動態新增/移除身分組
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化權限管理器"""
        if self._initialized:
            return
        
        self.permissions: Dict[str, List[str]] = {
            PermissionLevel.ADMIN: [],
            PermissionLevel.MEMBER: [],
        }
        
        # 系統級指令清單 (僅 admin 可執行)
        self.admin_only_commands: Set[str] = {
            'sync', 'reindex', 'tagcmd', 'fixcover', 'cleanup', 'setrole', 'del'
        }
        
        self._load_permissions()
        self._initialized = True
        logger.info("🔐 PermissionManager initialized")
    
    def _load_permissions(self) -> None:
        """從檔案載入權限設定"""
        if not PERMISSION_FILE.exists():
            logger.info("⚠️ permissions.json not found, creating default config")
            self._create_default_config()
            return
        
        try:
            with open(PERMISSION_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.permissions = data.get('roles', {
                PermissionLevel.ADMIN: [],
                PermissionLevel.MEMBER: [],
            })
            
            logger.info(f"✅ Loaded permissions: {len(self.permissions[PermissionLevel.ADMIN])} admin roles, "
                       f"{len(self.permissions[PermissionLevel.MEMBER])} member roles")
        except Exception as e:
            logger.error(f"❌ Failed to load permissions.json: {e}")
            self._create_default_config()
    
    def _create_default_config(self) -> None:
        """建立預設權限設定檔案"""
        PERMISSION_FILE.parent.mkdir(parents=True, exist_ok=True)
        
        default_config = {
            "version": "1.0.0",
            "description": "HentaiFetcher 權限設定檔案 - 階層式身分組管理",
            "roles": {
                PermissionLevel.ADMIN: [],
                PermissionLevel.MEMBER: []
            },
            "setup_instructions": {
                "step_1": "使用 /setrole add admin @RoleName 新增管理員身分組",
                "step_2": "使用 /setrole add member @RoleName 新增一般用戶身分組",
                "step_3": "使用 /setrole list 查看目前設定"
            }
        }
        
        self.permissions = default_config['roles']
        self._save_permissions()
        logger.info("✅ Created default permissions.json")
    
    def _save_permissions(self) -> None:
        """儲存權限設定到檔案"""
        try:
            config = {
                "version": "1.0.0",
                "description": "HentaiFetcher 權限設定檔案 - 階層式身分組管理",
                "roles": self.permissions,
                "setup_instructions": {
                    "step_1": "使用 /setrole add admin @RoleName 新增管理員身分組",
                    "step_2": "使用 /setrole add member @RoleName 新增一般用戶身分組",
                    "step_3": "使用 /setrole list 查看目前設定"
                }
            }
            
            with open(PERMISSION_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            logger.info("✅ Saved permissions.json")
        except Exception as e:
            logger.error(f"❌ Failed to save permissions.json: {e}")
    
    def add_role(self, level: str, role_id: str) -> bool:
        """
        新增身分組到權限等級
        
        Args:
            level: 權限等級 (admin/member)
            role_id: Discord Role ID (字串格式)
        
        Returns:
            bool: 是否成功新增
        """
        if level not in PermissionLevel.ALL_LEVELS:
            logger.error(f"❌ Invalid permission level: {level}")
            return False
        
        if role_id in self.permissions[level]:
            logger.warning(f"⚠️ Role {role_id} already exists in {level}")
            return False
        
        self.permissions[level].append(role_id)
        self._save_permissions()
        logger.info(f"✅ Added role {role_id} to {level}")
        return True
    
    def remove_role(self, level: str, role_id: str) -> bool:
        """
        從權限等級移除身分組
        
        Args:
            level: 權限等級 (admin/member)
            role_id: Discord Role ID (字串格式)
        
        Returns:
            bool: 是否成功移除
        """
        if level not in PermissionLevel.ALL_LEVELS:
            logger.error(f"❌ Invalid permission level: {level}")
            return False
        
        if role_id not in self.permissions[level]:
            logger.warning(f"⚠️ Role {role_id} not found in {level}")
            return False
        
        self.permissions[level].remove(role_id)
        self._save_permissions()
        logger.info(f"✅ Removed role {role_id} from {level}")
        return True
    
    def reload(self) -> None:
        """重新載入權限設定"""
        logger.info("🔄 Reloading permissions...")
        self._load_permissions()
    
    def get_user_level(self, user: discord.Member) -> Optional[str]:
        """
        取得用戶的權限等級
        
        Args:
            user: Discord Member 物件
        
        Returns:
            str: 權限等級 (admin/member) 或 None
        """
        user_role_ids = [str(role.id) for role in user.roles]
        
        # 優先檢查 admin
        for role_id in user_role_ids:
            if role_id in self.permissions[PermissionLevel.ADMIN]:
                return PermissionLevel.ADMIN
        
        # 回退機制：如果沒有設定任何管理員，且用戶擁有 Discord 管理員權限
        # 則視為臨時管理員（用於初始設定）
        if not self.permissions[PermissionLevel.ADMIN]:
            if user.guild_permissions.administrator:
                logger.debug(f"🔓 Fallback: {user.name} has Discord admin permissions, granting temporary admin access")
                return PermissionLevel.ADMIN
        
        # 再檢查 member
        for role_id in user_role_ids:
            if role_id in self.permissions[PermissionLevel.MEMBER]:
                return PermissionLevel.MEMBER
        
        return None
    
    def check_permission(self, user: discord.Member, command_name: str) -> tuple[bool, Optional[str]]:
        """
        檢查用戶是否有權限執行指令
        
        Args:
            user: Discord Member 物件
            command_name: 指令名稱 (例如: 'sync', 'dl')
        
        Returns:
            tuple[bool, Optional[str]]: (是否有權限, 錯誤訊息)
        """
        level = self.get_user_level(user)
        
        # 無任何身分組
        if level is None:
            return False, "❌ 您沒有使用此 Bot 的權限，請聯絡管理員設定身分組。"
        
        # Admin 可執行所有指令
        if level == PermissionLevel.ADMIN:
            return True, None
        
        # Member 無法執行系統級指令
        if command_name in self.admin_only_commands:
            return False, f"❌ `/{command_name}` 指令僅限管理員使用。"
        
        # Member 可執行一般指令
        return True, None
    
    def is_admin(self, user: discord.Member) -> bool:
        """
        檢查用戶是否為管理員
        
        包含回退機制：
        1. 如果已設定管理員角色，檢查用戶是否擁有這些角色
        2. 如果未設定任何管理員角色，檢查用戶是否擁有 Discord 管理員權限
        
        Args:
            user: Discord Member 物件
        
        Returns:
            bool: 是否為管理員
        """
        return self.get_user_level(user) == PermissionLevel.ADMIN
    
    def has_any_admins(self) -> bool:
        """
        檢查是否已設定任何管理員角色
        
        Returns:
            bool: 是否已設定管理員
        """
        return len(self.permissions[PermissionLevel.ADMIN]) > 0
    
    def get_all_permissions(self) -> Dict[str, List[str]]:
        """取得所有權限設定"""
        return self.permissions.copy()


# ==================== 全域單例實例 ====================
permission_manager = PermissionManager()


# ==================== 裝飾器: 權限檢查 ====================
def require_permission(command_name: str = None):
    """
    權限檢查裝飾器 - 用於 Discord Slash Command
    
    Usage:
        @app_commands.command()
        @require_permission("sync")
        async def sync(self, interaction: discord.Interaction):
            pass
    
    Args:
        command_name: 指令名稱，若為 None 則自動從函數名稱取得
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(self, interaction: discord.Interaction, *args, **kwargs):
            # 自動取得指令名稱
            cmd_name = command_name or func.__name__
            
            # 檢查權限
            has_permission, error_msg = permission_manager.check_permission(
                interaction.user, cmd_name
            )
            
            if not has_permission:
                await interaction.response.send_message(error_msg, ephemeral=True)
                return
            
            # 執行原函數
            return await func(self, interaction, *args, **kwargs)
        
        return wrapper
    return decorator


def require_admin():
    """
    管理員權限檢查裝飾器 - 僅允許 admin 執行
    
    Usage:
        @app_commands.command()
        @require_admin()
        async def dangerous_operation(self, interaction: discord.Interaction):
            pass
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(self, interaction: discord.Interaction, *args, **kwargs):
            if not permission_manager.is_admin(interaction.user):
                await interaction.response.send_message(
                    "❌ 此指令僅限管理員使用。", ephemeral=True
                )
                return
            
            return await func(self, interaction, *args, **kwargs)
        
        return wrapper
    return decorator

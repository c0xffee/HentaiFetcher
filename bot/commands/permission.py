#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
權限管理相關斜線指令

包含:
- /setrole add - 新增身分組到權限等級
- /setrole remove - 從權限等級移除身分組
- /setrole list - 查看目前權限設定
- /setrole reload - 重新載入權限設定
"""

import discord
from discord import app_commands

from core import permission_manager, PermissionLevel, require_admin, logger


def setup_permission_commands(bot):
    """設定權限管理相關指令到 Bot"""
    
    # 建立 /setrole 指令群組
    setrole_group = app_commands.Group(
        name="setrole",
        description="權限管理指令（僅限管理員）"
    )
    
    @setrole_group.command(name='add', description='新增身分組到權限等級')
    @app_commands.describe(
        level='權限等級 (admin/member)',
        role='Discord 身分組'
    )
    @app_commands.choices(level=[
        app_commands.Choice(name='👑 Admin (管理員)', value='admin'),
        app_commands.Choice(name='👤 Member (一般用戶)', value='member'),
    ])
    async def setrole_add(
        interaction: discord.Interaction,
        level: app_commands.Choice[str],
        role: discord.Role
    ):
        """新增身分組到權限等級"""
        # 檢查管理員權限
        if not permission_manager.is_admin(interaction.user):
            await interaction.response.send_message(
                "❌ 此指令僅限管理員使用。", ephemeral=True
            )
            return
        
        await interaction.response.defer(ephemeral=True)
        
        # 執行新增
        level_value = level.value
        role_id = str(role.id)
        success = permission_manager.add_role(level_value, role_id)
        
        if success:
            level_emoji = "👑" if level_value == "admin" else "👤"
            await interaction.followup.send(
                f"✅ 已將身分組 {role.mention} 新增到 **{level_emoji} {level.name}**\n"
                f"🔑 Role ID: `{role_id}`\n"
                f"💡 設定已立即生效",
                ephemeral=True
            )
            logger.info(f"[Permission] {interaction.user} added role {role.name} ({role_id}) to {level_value}")
        else:
            await interaction.followup.send(
                f"⚠️ 身分組 {role.mention} 已存在於 **{level.name}** 權限等級中",
                ephemeral=True
            )
    
    @setrole_group.command(name='remove', description='從權限等級移除身分組')
    @app_commands.describe(
        level='權限等級 (admin/member)',
        role='Discord 身分組'
    )
    @app_commands.choices(level=[
        app_commands.Choice(name='👑 Admin (管理員)', value='admin'),
        app_commands.Choice(name='👤 Member (一般用戶)', value='member'),
    ])
    async def setrole_remove(
        interaction: discord.Interaction,
        level: app_commands.Choice[str],
        role: discord.Role
    ):
        """從權限等級移除身分組"""
        # 檢查管理員權限
        if not permission_manager.is_admin(interaction.user):
            await interaction.response.send_message(
                "❌ 此指令僅限管理員使用。", ephemeral=True
            )
            return
        
        await interaction.response.defer(ephemeral=True)
        
        # 執行移除
        level_value = level.value
        role_id = str(role.id)
        success = permission_manager.remove_role(level_value, role_id)
        
        if success:
            level_emoji = "👑" if level_value == "admin" else "👤"
            await interaction.followup.send(
                f"✅ 已將身分組 {role.mention} 從 **{level_emoji} {level.name}** 移除\n"
                f"🔑 Role ID: `{role_id}`\n"
                f"💡 設定已立即生效",
                ephemeral=True
            )
            logger.info(f"[Permission] {interaction.user} removed role {role.name} ({role_id}) from {level_value}")
        else:
            await interaction.followup.send(
                f"⚠️ 身分組 {role.mention} 不存在於 **{level.name}** 權限等級中",
                ephemeral=True
            )
    
    @setrole_group.command(name='list', description='查看目前權限設定')
    async def setrole_list(interaction: discord.Interaction):
        """查看目前權限設定"""
        # 檢查管理員權限
        if not permission_manager.is_admin(interaction.user):
            await interaction.response.send_message(
                "❌ 此指令僅限管理員使用。", ephemeral=True
            )
            return
        
        await interaction.response.defer(ephemeral=True)
        
        # 取得所有權限設定
        all_perms = permission_manager.get_all_permissions()
        admin_roles = all_perms.get(PermissionLevel.ADMIN, [])
        member_roles = all_perms.get(PermissionLevel.MEMBER, [])
        
        # 檢查是否有設定管理員
        has_admins = permission_manager.has_any_admins()
        
        # 建立 Embed
        embed = discord.Embed(
            title="🔐 權限設定總覽",
            description="目前的身分組權限配置" + (
                "\n\n⚠️ **回退模式啟用**：未設定管理員角色時，擁有 Discord 管理員權限的人可執行管理指令。"
                if not has_admins else ""
            ),
            color=discord.Color.orange() if not has_admins else discord.Color.blue()
        )
        
        # Admin 身分組
        admin_text = ""
        if admin_roles:
            for role_id in admin_roles:
                role = interaction.guild.get_role(int(role_id))
                if role:
                    admin_text += f"• {role.mention} (`{role_id}`)\n"
                else:
                    admin_text += f"• ⚠️ 未知身分組 (`{role_id}`)\n"
        else:
            admin_text = "*(尚未設定)*"
        
        embed.add_field(
            name="👑 Admin (管理員)",
            value=admin_text,
            inline=False
        )
        
        # Member 身分組
        member_text = ""
        if member_roles:
            for role_id in member_roles:
                role = interaction.guild.get_role(int(role_id))
                if role:
                    member_text += f"• {role.mention} (`{role_id}`)\n"
                else:
                    member_text += f"• ⚠️ 未知身分組 (`{role_id}`)\n"
        else:
            member_text = "*(尚未設定)*"
        
        embed.add_field(
            name="👤 Member (一般用戶)",
            value=member_text,
            inline=False
        )
        
        # 權限說明
        embed.add_field(
            name="📋 權限說明",
            value=(
                "**Admin**: 可執行所有指令（包含系統級指令）\n"
                "**Member**: 可執行一般指令（下載、搜尋、查看）\n"
                "\n"
                "🔒 **系統級指令** (僅 Admin):\n"
                "`/sync`, `/reindex`, `/tagcmd`, `/fixcover`, `/cleanup`, `/setrole`"
            ),
            inline=False
        )
        
        # 顯示執行者的角色 ID（方便設定）
        user_roles_text = ""
        for role in interaction.user.roles:
            if role.name != "@everyone":
                user_roles_text += f"• {role.mention} - `{role.id}`\n"
        
        if user_roles_text:
            embed.add_field(
                name=f"🎭 你的角色 ID（可用於手動設定）",
                value=user_roles_text,
                inline=False
            )
        
        embed.set_footer(text="💡 使用 /setrole add/remove 管理權限")
        
        await interaction.followup.send(embed=embed, ephemeral=True)
    
    @setrole_group.command(name='reload', description='重新載入權限設定')
    async def setrole_reload(interaction: discord.Interaction):
        """重新載入權限設定（從 permissions.json）"""
        # 檢查管理員權限
        if not permission_manager.is_admin(interaction.user):
            await interaction.response.send_message(
                "❌ 此指令僅限管理員使用。", ephemeral=True
            )
            return
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            permission_manager.reload()
            
            # 取得重新載入後的設定
            all_perms = permission_manager.get_all_permissions()
            admin_count = len(all_perms.get(PermissionLevel.ADMIN, []))
            member_count = len(all_perms.get(PermissionLevel.MEMBER, []))
            
            await interaction.followup.send(
                f"✅ 已重新載入權限設定\n"
                f"👑 Admin: {admin_count} 個身分組\n"
                f"👤 Member: {member_count} 個身分組\n"
                f"💡 設定已立即生效",
                ephemeral=True
            )
            logger.info(f"[Permission] {interaction.user} reloaded permissions (admin={admin_count}, member={member_count})")
        except Exception as e:
            await interaction.followup.send(
                f"❌ 重新載入失敗: {e}",
                ephemeral=True
            )
            logger.error(f"[Permission] Failed to reload: {e}")
    
    # 註冊指令群組到 Bot
    bot.tree.add_command(setrole_group)
    logger.info("✅ Registered /setrole command group")

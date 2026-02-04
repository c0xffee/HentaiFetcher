"""
管理員相關斜線指令

包含:
- /sync - 強制同步斜線指令（管理員專用）
- /del - 刪除指定本本（管理員專用）
"""

import os
import discord
from discord import app_commands
from pathlib import Path

from core import permission_manager, logger
from services.index_service import find_item_by_id
from bot.views.delete_view import DeleteConfirmView


def setup_admin_commands(bot):
    """設定管理員相關指令到 Bot"""
    
    @bot.tree.command(name='sync', description='強制同步斜線指令（管理員專用）')
    async def sync_command(interaction: discord.Interaction):
        """強制同步斜線指令到 Discord"""
        # 檢查權限（使用新的權限系統）
        if not permission_manager.is_admin(interaction.user):
            await interaction.response.send_message("❌ 此指令僅限管理員使用。", ephemeral=True)
            return
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            # 同步到當前伺服器
            bot.tree.copy_global_to(guild=interaction.guild)
            synced = await bot.tree.sync(guild=interaction.guild)
            await interaction.followup.send(f"✅ 已同步 **{len(synced)}** 個斜線指令到此伺服器\n💡 新參數應該立即生效", ephemeral=True)
            logger.info(f"手動同步指令到 {interaction.guild.name}: {len(synced)} 個")
        except Exception as e:
            await interaction.followup.send(f"❌ 同步失敗: {e}", ephemeral=True)
            logger.error(f"手動同步指令失敗: {e}")

    @bot.tree.command(name='del', description='刪除指定本本（管理員專用）')
    @app_commands.describe(gallery_id='要刪除的本本號碼 (nhentai ID)')
    async def delete_command(interaction: discord.Interaction, gallery_id: str):
        """刪除指定的本本"""
        # 檢查權限
        if not permission_manager.is_admin(interaction.user):
            await interaction.response.send_message("❌ 此指令僅限管理員使用。", ephemeral=True)
            return
        
        # 查詢本本資訊
        item = find_item_by_id(gallery_id)
        
        if not item:
            await interaction.response.send_message(
                f"❌ 找不到本本 `#{gallery_id}`\n"
                f"💡 請確認號碼是否正確",
                ephemeral=True
            )
            return
        
        # 取得資料夾資訊
        folder_path = item.get('folder_path', '')
        title = item.get('title', '未知標題')
        
        # 計算頁數和檔案大小
        page_count = 0
        file_size_mb = 0.0
        
        try:
            folder = Path(folder_path)
            if folder.exists():
                # 計算檔案大小
                total_size = sum(f.stat().st_size for f in folder.rglob('*') if f.is_file())
                file_size_mb = total_size / (1024 * 1024)
                
                # 從 annotation 或檔案數量估算頁數
                annotation = item.get('annotation', '')
                if 'p |' in annotation or 'p|' in annotation:
                    import re
                    match = re.search(r'(\d+)\s*p', annotation)
                    if match:
                        page_count = int(match.group(1))
                
                if page_count == 0:
                    # 計算圖片數量
                    image_exts = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
                    page_count = sum(1 for f in folder.iterdir() 
                                    if f.is_file() and f.suffix.lower() in image_exts)
        except Exception as e:
            logger.warning(f"計算檔案資訊失敗: {e}")
        
        # 建立確認 Embed
        embed = discord.Embed(
            title="⚠️ 確認刪除？",
            description=f"**#{gallery_id}**\n{title}",
            color=discord.Color.red()
        )
        embed.add_field(
            name="📊 檔案資訊",
            value=f"📄 {page_count} 頁 | 📦 {file_size_mb:.1f} MB",
            inline=False
        )
        embed.set_footer(text="⏰ 60 秒後自動取消")
        
        # 建立確認對話框
        view = DeleteConfirmView(
            gallery_id=gallery_id,
            title=title,
            folder_path=folder_path,
            page_count=page_count,
            file_size_mb=file_size_mb
        )
        
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        
        # 等待用戶回應
        await view.wait()
        
        # 更新訊息顯示結果
        result_message = view.get_result_message()
        
        # 禁用按鈕
        for item_view in view.children:
            if hasattr(item_view, 'disabled'):
                item_view.disabled = True
        
        # 更新 Embed
        if view.deleted:
            embed.title = "✅ 刪除完成"
            embed.color = discord.Color.green()
        elif view.value is False and not view.error_message:
            embed.title = "❌ 已取消"
            embed.color = discord.Color.greyple()
        else:
            embed.title = "❌ 刪除失敗"
            embed.color = discord.Color.red()
        
        embed.description = result_message
        embed.remove_field(0)  # 移除檔案資訊欄位
        embed.set_footer(text="")
        
        await interaction.edit_original_response(embed=embed, view=view)

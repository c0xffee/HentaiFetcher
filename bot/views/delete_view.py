"""
Delete View - 刪除確認對話框
"""

import shutil
import discord
from discord import ui
from pathlib import Path
from typing import Optional
import logging

from .base import BaseView

logger = logging.getLogger('HentaiFetcher.views')


class DeleteConfirmView(BaseView):
    """
    刪除確認對話框
    
    顯示本本資訊並要求確認刪除
    防止手殘誤刪
    """
    
    def __init__(
        self, 
        gallery_id: str,
        title: str,
        folder_path: str,
        page_count: int = 0,
        file_size_mb: float = 0.0,
        *, 
        timeout: float = 60
    ):
        """
        Args:
            gallery_id: nhentai Gallery ID
            title: 本本標題
            folder_path: 資料夾路徑
            page_count: 頁數
            file_size_mb: 檔案大小 (MB)
            timeout: 超時秒數 (預設 60 秒)
        """
        super().__init__(timeout=timeout)
        self.gallery_id = gallery_id
        self.title = title
        self.folder_path = folder_path
        self.page_count = page_count
        self.file_size_mb = file_size_mb
        self.value: Optional[bool] = None
        self.deleted: bool = False
        self.error_message: Optional[str] = None
    
    @ui.button(label='🗑️ 確認刪除', style=discord.ButtonStyle.danger)
    async def confirm_delete(self, interaction: discord.Interaction, button: ui.Button):
        """確認刪除按鈕"""
        await interaction.response.defer()
        
        try:
            folder = Path(self.folder_path)
            
            if not folder.exists():
                self.error_message = f"資料夾不存在: {self.folder_path}"
                self.value = False
                self.stop()
                return
            
            # 執行刪除
            shutil.rmtree(folder)
            
            self.deleted = True
            self.value = True
            logger.info(f"🗑️ 已刪除本本: {self.gallery_id} - {self.title}")
            
        except PermissionError:
            self.error_message = "權限不足，無法刪除資料夾"
            self.value = False
            logger.error(f"❌ 刪除失敗 (權限不足): {self.folder_path}")
        except Exception as e:
            self.error_message = f"刪除失敗: {str(e)}"
            self.value = False
            logger.error(f"❌ 刪除失敗: {e}")
        
        self.stop()
    
    @ui.button(label='❌ 取消', style=discord.ButtonStyle.secondary)
    async def cancel_delete(self, interaction: discord.Interaction, button: ui.Button):
        """取消按鈕"""
        self.value = False
        self.stop()
        await interaction.response.defer()
    
    def get_result_message(self) -> str:
        """取得操作結果訊息"""
        if self.deleted:
            return (
                f"✅ **已刪除** `#{self.gallery_id}`\n"
                f"📖 {self.title}\n"
                f"📄 {self.page_count} 頁 | 📦 {self.file_size_mb:.1f} MB"
            )
        elif self.error_message:
            return f"❌ **刪除失敗**\n{self.error_message}"
        else:
            return "❌ **已取消刪除**"

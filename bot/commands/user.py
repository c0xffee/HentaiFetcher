"""
用戶收藏列表指令
=================
功能:
- /user - 查看指定用戶的下載收藏列表
- 支援排序功能 (時間/收藏數/隨機)
- 支援分頁顯示
"""

import discord
from discord import app_commands
from typing import Optional

from core import logger


def setup_user_commands(bot):
    """設定用戶收藏相關指令到 Bot"""
    
    @bot.tree.command(name='user', description='查看用戶的下載收藏列表')
    @app_commands.describe(
        user='要查看的用戶 (留空查看自己)',
        sort='排序方式 (預設: 時間)',
    )
    @app_commands.choices(sort=[
        app_commands.Choice(name='📅 時間排序 (最新優先)', value='time'),
        app_commands.Choice(name='⭐ 收藏數排序', value='favorites'),
        app_commands.Choice(name='🎲 隨機排序', value='random'),
    ])
    async def user_command(
        interaction: discord.Interaction,
        user: Optional[discord.Member] = None,
        sort: str = 'time'
    ):
        """查看用戶的下載收藏列表"""
        await interaction.response.defer()
        
        # 如果沒有指定用戶，使用命令發起者
        target_user = user or interaction.user
        target_user_id = str(target_user.id)
        
        try:
            from pathlib import Path
            from eagle_library import EagleLibrary
            from bot.views import UserListView
            import json
            
            # 收集該用戶下載的所有項目
            user_items = []  # List[Dict] 包含完整資訊
            
            # 1. 從 Eagle Library 搜尋
            try:
                eagle = EagleLibrary()
                eagle_items = eagle.get_all_items()
                
                for item in eagle_items:
                    # 讀取 metadata.json 檢查 downloaded_by
                    folder_path = item.get('folder_path', '')
                    if folder_path:
                        metadata_path = Path(folder_path) / 'metadata.json'
                        if metadata_path.exists():
                            try:
                                with open(metadata_path, 'r', encoding='utf-8') as f:
                                    metadata = json.load(f)
                                    downloaded_by = metadata.get('downloaded_by', {})
                                    if downloaded_by.get('user_id') == target_user_id:
                                        # 合併資訊
                                        item_data = {
                                            'nhentai_id': item.get('nhentai_id', ''),
                                            'title': metadata.get('name', item.get('title', '')),
                                            'source': 'eagle',
                                            'folder_path': folder_path,
                                            'web_url': item.get('web_url', ''),
                                            'tags': metadata.get('tags', []),
                                            'annotation': metadata.get('annotation', ''),
                                            'downloaded_by': downloaded_by,
                                            'favorites': 0  # 待從 annotation 解析
                                        }
                                        
                                        # 從 annotation 解析收藏數
                                        annotation = item_data['annotation']
                                        if annotation:
                                            import re
                                            match = re.search(r'❤️ 收藏數: (\d+)', annotation)
                                            if match:
                                                item_data['favorites'] = int(match.group(1))
                                        
                                        user_items.append(item_data)
                            except Exception as e:
                                logger.debug(f"讀取 Eagle metadata 失敗: {e}")
            except Exception as e:
                logger.debug(f"Eagle Library 搜尋失敗: {e}")
            
            # 2. 從 downloads/ 資料夾搜尋
            from core.config import DOWNLOAD_DIR
            if DOWNLOAD_DIR.exists():
                for folder in DOWNLOAD_DIR.iterdir():
                    if not folder.is_dir():
                        continue
                    
                    metadata_path = folder / 'metadata.json'
                    if metadata_path.exists():
                        try:
                            with open(metadata_path, 'r', encoding='utf-8') as f:
                                metadata = json.load(f)
                                downloaded_by = metadata.get('downloaded_by', {})
                                
                                if downloaded_by.get('user_id') == target_user_id:
                                    # 取得 nhentai ID
                                    nhentai_id = metadata.get('gallery_id', '')
                                    if not nhentai_id:
                                        url = metadata.get('url', '')
                                        import re
                                        match = re.search(r'/g/(\d+)', url)
                                        if match:
                                            nhentai_id = match.group(1)
                                    
                                    # 檢查是否已經在 Eagle 中（避免重複）
                                    if not any(item['nhentai_id'] == nhentai_id for item in user_items):
                                        item_data = {
                                            'nhentai_id': nhentai_id,
                                            'title': metadata.get('name', folder.name),
                                            'source': 'downloads',
                                            'folder_path': str(folder),
                                            'web_url': '',
                                            'tags': metadata.get('tags', []),
                                            'annotation': metadata.get('annotation', ''),
                                            'downloaded_by': downloaded_by,
                                            'favorites': 0
                                        }
                                        
                                        # 從 annotation 解析收藏數
                                        annotation = item_data['annotation']
                                        if annotation:
                                            import re
                                            match = re.search(r'❤️ 收藏數: (\d+)', annotation)
                                            if match:
                                                item_data['favorites'] = int(match.group(1))
                                        
                                        user_items.append(item_data)
                        except Exception as e:
                            logger.debug(f"讀取 downloads metadata 失敗 ({folder.name}): {e}")
            
            # 檢查是否有結果
            if not user_items:
                if target_user.id == interaction.user.id:
                    await interaction.followup.send(
                        f"📂 你還沒有下載過任何本本\n使用 `/dl` 指令開始收藏吧！",
                        ephemeral=True
                    )
                else:
                    await interaction.followup.send(
                        f"📂 {target_user.mention} 還沒有下載過任何本本",
                        ephemeral=True
                    )
                return
            
            # 建立 View 並顯示
            view = UserListView(
                user=target_user,
                items=user_items,
                sort_mode=sort,
                requester_id=interaction.user.id
            )
            
            embed = view.get_embed()
            await interaction.followup.send(embed=embed, view=view)
            
        except Exception as e:
            logger.error(f"/user 指令錯誤: {e}", exc_info=True)
            await interaction.followup.send(
                f"❌ 查詢失敗: {str(e)}",
                ephemeral=True
            )

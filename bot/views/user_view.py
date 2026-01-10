"""
User List View - 用戶收藏列表互動視圖
====================================
功能:
- 顯示指定用戶的下載收藏列表
- 分頁顯示 (每頁 15 筆)
- 排序功能 (時間/收藏數/隨機)
- 作品選擇 Select Menu
- Tag 篩選功能
"""

import discord
from discord import ui
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime, timezone, timedelta
import logging
import random

from .base import BaseView, TIMEOUT_SECONDS
from services.tag_translator import get_translator

logger = logging.getLogger('HentaiFetcher.views')

# 每頁顯示數量
ITEMS_PER_PAGE = 15


class UserListView(BaseView):
    """用戶收藏列表互動視圖"""
    
    def __init__(
        self,
        user: discord.Member,
        items: List[Dict[str, Any]],
        sort_mode: str = 'time',
        requester_id: int = None,
        *,
        timeout: float = TIMEOUT_SECONDS
    ):
        super().__init__(timeout=timeout)
        
        self.user = user
        self.all_items = items  # 完整列表（用於篩選）
        self.items = items.copy()  # 當前顯示的列表
        self.sort_mode = sort_mode
        self.requester_id = requester_id
        self.current_page = 0
        self.total_pages = max(1, (len(items) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE)
        self.selected_tag_filter = None  # Tag 篩選
        
        # 執行初始排序
        self._sort_items(sort_mode)
        
        # 加入 Select Menu
        self._update_select_menu()
        
        # 更新按鈕狀態
        self._update_buttons()
    
    def _update_select_menu(self):
        """更新 Select Menu"""
        # 移除舊的 Select
        for item in self.children[:]:
            if isinstance(item, ui.Select):
                self.remove_item(item)
        
        # 加入項目選擇 Select
        select = UserItemSelect(self.items, self.current_page)
        self.add_item(select)
        
        # 加入 Tag 篩選 Select (如果有可用標籤)
        tag_select = UserTagFilterSelect(self.all_items, self.selected_tag_filter)
        self.add_item(tag_select)
    
    def _update_buttons(self):
        """更新按鈕啟用狀態"""
        # 上一頁按鈕
        self.prev_button.disabled = (self.current_page <= 0)
        # 下一頁按鈕
        self.next_button.disabled = (self.current_page >= self.total_pages - 1)
        # 更新頁碼按鈕標籤
        self.page_button.label = f"{self.current_page + 1} / {self.total_pages}"
        # 更新排序按鈕標籤
        sort_labels = {
            "time": "📅 時間排序",
            "favorites": "⭐ 收藏數",
            "random": "🎲 隨機"
        }
        self.sort_button.label = sort_labels.get(self.sort_mode, "📊 排序")
    
    def _sort_items(self, mode: str):
        """排序項目"""
        if mode == "favorites":
            # 按收藏數排序（從高到低）
            self.items.sort(key=lambda x: int(x.get('favorites', 0)), reverse=True)
        elif mode == "random":
            # 隨機排序
            random.shuffle(self.items)
        else:  # time
            # 按下載時間排序（最新優先）
            def get_timestamp(item):
                downloaded_by = item.get('downloaded_by', {})
                timestamp = downloaded_by.get('timestamp', '')
                if timestamp:
                    try:
                        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        return dt.timestamp()
                    except:
                        pass
                return 0
            
            self.items.sort(key=get_timestamp, reverse=True)
        
        self.sort_mode = mode
        self.current_page = 0
        self.total_pages = max(1, (len(self.items) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE)
    
    def _apply_tag_filter(self, tag: Optional[str]):
        """應用 Tag 篩選"""
        self.selected_tag_filter = tag
        
        if tag:
            # 篩選包含該標籤的項目
            self.items = [
                item for item in self.all_items
                if tag in item.get('tags', [])
            ]
        else:
            # 顯示全部
            self.items = self.all_items.copy()
        
        # 重新排序
        self._sort_items(self.sort_mode)
        self.current_page = 0
        self.total_pages = max(1, (len(self.items) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE)
    
    def get_page_content(self) -> str:
        """取得當前頁面內容"""
        start_idx = self.current_page * ITEMS_PER_PAGE
        end_idx = min(start_idx + ITEMS_PER_PAGE, len(self.items))
        page_items = self.items[start_idx:end_idx]
        
        lines = []
        for i, item in enumerate(page_items, start=start_idx + 1):
            nhentai_id = item.get('nhentai_id', '')
            title = item.get('title', '未知')
            source = item.get('source', '')
            favorites = item.get('favorites', 0)
            
            source_emoji = "🦅" if source == 'eagle' else "📁"
            
            # 截斷標題
            display_title = title[:40] + "..." if len(title) > 40 else title
            
            # 建立項目行
            line = f"`{i}.` {source_emoji} **#{nhentai_id}**"
            if favorites > 0:
                line += f" ❤️ {favorites}"
            line += f" {display_title}"
            
            lines.append(line)
        
        return "\n".join(lines)
    
    def get_embed(self) -> discord.Embed:
        """建立 Embed"""
        # 標題
        if self.user:
            title = f"👤 {self.user.display_name} 的收藏"
        else:
            title = "👤 用戶收藏"
        
        # 描述
        description = self.get_page_content()
        
        # 顏色（根據用戶的角色顏色）
        color = self.user.color if self.user and self.user.color != discord.Color.default() else discord.Color.blue()
        
        embed = discord.Embed(
            title=title,
            description=description,
            color=color
        )
        
        # 統計資訊
        eagle_count = sum(1 for item in self.items if item.get('source') == 'eagle')
        downloads_count = sum(1 for item in self.items if item.get('source') == 'downloads')
        
        stats_text = f"🦅 Eagle: **{eagle_count}** | 📁 下載: **{downloads_count}** | 📦 總計: **{len(self.items)}**"
        
        if self.selected_tag_filter:
            # 顯示篩選標籤
            translator = get_translator()
            translated_tag = translator.translate(self.selected_tag_filter)
            stats_text += f"\n🏷️ 篩選: `{translated_tag}`"
        
        embed.add_field(
            name="📊 統計",
            value=stats_text,
            inline=False
        )
        
        # Footer
        sort_labels = {"time": "時間", "favorites": "收藏數", "random": "隨機"}
        footer_text = f"頁 {self.current_page + 1}/{self.total_pages} | 排序: {sort_labels.get(self.sort_mode, '預設')}"
        if len(self.all_items) != len(self.items):
            footer_text += f" | 已篩選 {len(self.all_items) - len(self.items)} 項"
        embed.set_footer(text=footer_text)
        
        # 用戶頭像
        if self.user:
            embed.set_thumbnail(url=self.user.display_avatar.url)
        
        return embed
    
    @ui.button(label="⬅️ 上一頁", style=discord.ButtonStyle.secondary, row=4)
    async def prev_button(self, interaction: discord.Interaction, button: ui.Button):
        """上一頁按鈕"""
        if self.current_page > 0:
            self.current_page -= 1
            self._update_select_menu()
            self._update_buttons()
            await interaction.response.edit_message(embed=self.get_embed(), view=self)
        else:
            await interaction.response.defer()
    
    @ui.button(label="1 / 1", style=discord.ButtonStyle.primary, disabled=True, row=4)
    async def page_button(self, interaction: discord.Interaction, button: ui.Button):
        """頁碼顯示（不可點擊）"""
        await interaction.response.defer()
    
    @ui.button(label="➡️ 下一頁", style=discord.ButtonStyle.secondary, row=4)
    async def next_button(self, interaction: discord.Interaction, button: ui.Button):
        """下一頁按鈕"""
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self._update_select_menu()
            self._update_buttons()
            await interaction.response.edit_message(embed=self.get_embed(), view=self)
        else:
            await interaction.response.defer()
    
    @ui.button(label="📊 排序", style=discord.ButtonStyle.secondary, row=4)
    async def sort_button(self, interaction: discord.Interaction, button: ui.Button):
        """排序按鈕 - 循環切換排序方式"""
        # 循環切換排序
        sort_cycle = ["time", "favorites", "random"]
        current_index = sort_cycle.index(self.sort_mode)
        next_mode = sort_cycle[(current_index + 1) % len(sort_cycle)]
        
        self._sort_items(next_mode)
        self._update_select_menu()
        self._update_buttons()
        
        await interaction.response.edit_message(embed=self.get_embed(), view=self)


class UserItemSelect(ui.Select):
    """用戶收藏項目選擇下拉選單"""
    
    def __init__(self, items: List[Dict[str, Any]], current_page: int):
        self.items = items
        self.current_page = current_page
        
        # 建立選項
        start_idx = current_page * ITEMS_PER_PAGE
        end_idx = min(start_idx + ITEMS_PER_PAGE, len(items))
        page_items = items[start_idx:end_idx]
        
        options = []
        seen_values = set()
        for i, item in enumerate(page_items, start=start_idx + 1):
            nhentai_id = item.get('nhentai_id', '')
            title = item.get('title', '未知')
            source = item.get('source', '')
            
            source_emoji = "🦅" if source == 'eagle' else "📁"
            
            # 截斷標題以符合 Discord 限制
            label = f"{i}. #{nhentai_id}"[:25]
            description = f"{source_emoji} {title}"[:50]
            
            # 確保 value 唯一（使用 nhentai_id + 索引）
            value = f"{nhentai_id}_{i}"
            if value in seen_values:
                value = f"{nhentai_id}_{i}_{start_idx}"
            seen_values.add(value)
            
            options.append(discord.SelectOption(
                label=label,
                description=description,
                value=value,
                emoji=source_emoji
            ))
        
        if not options:
            options.append(discord.SelectOption(
                label="無項目",
                value="_none_",
                description="當前頁面沒有項目"
            ))
        
        super().__init__(
            placeholder="🔍 選擇作品查看詳情...",
            options=options,
            custom_id=f"user_item_select_{current_page}",
            row=0
        )
    
    async def callback(self, interaction: discord.Interaction):
        """選擇項目後顯示詳情"""
        selected_value = self.values[0]
        
        if selected_value == "_none_":
            await interaction.response.send_message("❌ 無可用項目", ephemeral=True)
            return
        
        await interaction.response.defer()
        
        try:
            # 從 value 提取 nhentai_id（格式：nhentai_id_索引）
            selected_id = selected_value.split('_')[0]
            
            # 使用 show_item_detail 顯示詳情
            from bot.views.helpers import show_item_detail
            await show_item_detail(
                interaction=interaction,
                gallery_id=selected_id,
                show_cover=True,
                title_prefix=""
            )
        except Exception as e:
            logger.error(f"顯示項目詳情失敗: {e}", exc_info=True)
            await interaction.followup.send(f"❌ 載入失敗: {str(e)}", ephemeral=True)


class UserTagFilterSelect(ui.Select):
    """Tag 篩選下拉選單"""
    
    def __init__(self, all_items: List[Dict[str, Any]], current_filter: Optional[str]):
        self.all_items = all_items
        self.current_filter = current_filter
        
        # 統計所有標籤出現次數
        tag_counts = {}
        for item in all_items:
            tags = item.get('tags', [])
            for tag in tags:
                # 只統計非前綴標籤（排除 artist:, parody: 等）
                if not any(tag.startswith(prefix) for prefix in ['artist:', 'parody:', 'group:', 'language:', 'character:', 'type:']):
                    tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # 排序並取前 24 個最常見標籤
        sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:24]
        
        # 建立選項
        options = []
        
        # 第一個選項：顯示全部
        options.append(discord.SelectOption(
            label="📦 顯示全部",
            value="_all_",
            description=f"顯示所有 {len(all_items)} 個項目",
            default=(current_filter is None)
        ))
        
        # 標籤選項
        translator = get_translator()
        seen_values = {"_all_"}  # 追蹤已使用的 value
        for tag, count in sorted_tags:
            translated_tag = translator.translate(tag)
            is_selected = (current_filter == tag)
            
            # 確保 value 唯一（若重複則跳過）
            if tag in seen_values:
                continue
            seen_values.add(tag)
            
            options.append(discord.SelectOption(
                label=translated_tag[:25],  # Discord 限制
                value=tag,
                description=f"{count} 個項目",
                emoji="🏷️",
                default=is_selected
            ))
        
        if len(options) == 1:  # 只有"顯示全部"
            options.append(discord.SelectOption(
                label="無可用標籤",
                value="_none_",
                description="此用戶的收藏沒有標籤"
            ))
        
        super().__init__(
            placeholder="🏷️ 選擇標籤篩選...",
            options=options,
            custom_id="user_tag_filter",
            row=1
        )
    
    async def callback(self, interaction: discord.Interaction):
        """選擇標籤後篩選"""
        selected_value = self.values[0]
        
        if selected_value == "_none_":
            await interaction.response.send_message("❌ 無可用標籤", ephemeral=True)
            return
        
        # 取得父 View
        view = self.view
        if not isinstance(view, UserListView):
            await interaction.response.send_message("❌ 內部錯誤", ephemeral=True)
            return
        
        # 應用篩選
        if selected_value == "_all_":
            view._apply_tag_filter(None)
        else:
            view._apply_tag_filter(selected_value)
        
        view._update_select_menu()
        view._update_buttons()
        
        await interaction.response.edit_message(embed=view.get_embed(), view=view)

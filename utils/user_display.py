#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
User Display Utilities
=======================
用於處理下載者資訊的動態顯示，能應對用戶改名或離開伺服器的情況
"""

import discord
from typing import Optional, Dict
from datetime import datetime, timezone, timedelta

def get_user_display_name(guild: discord.Guild, user_id: str, fallback_username: str) -> str:
    """
    取得用戶的顯示名稱（動態更新）
    
    優先從 Discord API 取得最新名稱，若用戶已離開則使用快照名稱
    
    Args:
        guild: Discord Guild 物件
        user_id: Discord User ID (字串格式)
        fallback_username: metadata 中儲存的快照名稱
    
    Returns:
        str: 用戶顯示名稱
    """
    try:
        # 嘗試從伺服器取得最新的成員資訊
        member = guild.get_member(int(user_id))
        if member:
            # 用戶仍在伺服器，使用最新的顯示名稱
            return member.display_name
        else:
            # 用戶已離開伺服器，使用快照名稱
            return f"{fallback_username} (已離開)"
    except (ValueError, AttributeError):
        # user_id 格式錯誤或其他異常，使用快照名稱
        return fallback_username


def format_downloader_info(
    downloaded_by: Optional[Dict[str, str]],
    guild: Optional[discord.Guild] = None,
    show_mention: bool = False
) -> Optional[str]:
    """
    格式化下載者資訊為顯示文字
    
    Args:
        downloaded_by: metadata.json 中的 downloaded_by 欄位
        guild: Discord Guild 物件（可選，若提供則可取得最新用戶名稱）
        show_mention: 是否使用 Discord mention 格式（僅當有 guild 時有效）
    
    Returns:
        str: 格式化的下載者資訊，例如「👤 由 UserA 下載於 01-10 19:22」
        None: 若沒有下載者資訊
    """
    if not downloaded_by:
        return None
    
    user_id = downloaded_by.get('user_id', '')
    username = downloaded_by.get('username', 'Unknown')
    timestamp = downloaded_by.get('timestamp', '')
    
    # 取得顯示名稱
    if guild:
        display_name = get_user_display_name(guild, user_id, username)
    else:
        display_name = username
    
    # 格式化時間戳記（轉換為台灣時間 UTC+8，顯示 MM-DD HH:MM）
    datetime_str = ""
    if timestamp:
        try:
            # 解析 UTC 時間
            dt_utc = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            # 轉換為台灣時間（UTC+8）
            taiwan_tz = timezone(timedelta(hours=8))
            dt_taiwan = dt_utc.astimezone(taiwan_tz)
            # 格式化為 MM-DD HH:MM
            datetime_str = dt_taiwan.strftime('%m-%d %H:%M')
        except:
            # 降級處理：只顯示日期
            datetime_str = timestamp[:10] if len(timestamp) >= 10 else ""
    
    # 建立顯示文字
    if show_mention and guild and user_id:
        # 使用 Discord mention 格式
        mention = f"<@{user_id}>"
        if datetime_str:
            return f"👤 由 {mention} 下載於 {datetime_str}"
        else:
            return f"👤 由 {mention} 下載"
    else:
        # 純文字格式
        if datetime_str:
            return f"👤 由 {display_name} 下載於 {datetime_str}"
        else:
            return f"👤 由 {display_name} 下載"


def create_downloader_data(user: discord.Member) -> Dict[str, str]:
    """
    建立下載者資料結構
    
    Args:
        user: Discord Member 物件
    
    Returns:
        dict: downloaded_by 資料結構
    """
    return {
        "user_id": str(user.id),
        "username": user.display_name,
        "timestamp": datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    }


def get_downloader_mention(user_id: str) -> str:
    """
    取得用戶的 Discord mention 字串
    
    Args:
        user_id: Discord User ID (字串格式)
    
    Returns:
        str: Discord mention 格式，例如 <@123456789>
    """
    return f"<@{user_id}>"

"""臨時腳本：查詢 Discord 伺服器的所有角色資訊"""
import discord
import os
from dotenv import load_dotenv
import asyncio

load_dotenv()

intents = discord.Intents.default()
intents.guilds = True
intents.members = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"\n✅ Bot 已連線: {client.user}")
    print(f"✅ 已連接到 {len(client.guilds)} 個伺服器\n")
    
    for guild in client.guilds:
        print(f"{'='*60}")
        print(f"📋 伺服器: {guild.name} (ID: {guild.id})")
        print(f"{'='*60}")
        print(f"\n🎭 角色列表 (共 {len(guild.roles)} 個):\n")
        
        # 按照位置排序（最高權限在上）
        sorted_roles = sorted(guild.roles, key=lambda r: r.position, reverse=True)
        
        for role in sorted_roles:
            # 顯示角色資訊
            color_hex = f"#{role.color.value:06x}" if role.color.value else "無顏色"
            members_count = len(role.members)
            
            print(f"  • {role.name}")
            print(f"    └─ ID: {role.id}")
            print(f"    └─ 顏色: {color_hex}")
            print(f"    └─ 成員數: {members_count}")
            print(f"    └─ 位置: {role.position}")
            
            # 如果角色名稱包含 "c0xffee"（不區分大小寫）
            if "c0xffee" in role.name.lower():
                print(f"    └─ ⭐ 這是你要找的角色！")
            
            print()
    
    await client.close()

async def main():
    try:
        token = os.getenv("DISCORD_TOKEN")
        if not token:
            print("❌ 找不到 DISCORD_TOKEN")
            return
        
        await client.start(token)
    except Exception as e:
        print(f"❌ 錯誤: {e}")

if __name__ == "__main__":
    asyncio.run(main())

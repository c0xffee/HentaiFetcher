"""臨時指令：顯示伺服器的所有角色 ID"""
import discord
from discord import app_commands
from discord.ext import commands
import os
from dotenv import load_dotenv

load_dotenv()

class DebugCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="showroles", description="顯示伺服器的所有角色（含 ID）")
    async def show_roles(self, interaction: discord.Interaction):
        """顯示伺服器的所有角色和 ID"""
        
        guild = interaction.guild
        if not guild:
            await interaction.response.send_message("❌ 此指令只能在伺服器中使用", ephemeral=True)
            return
        
        # 建立角色列表（按權限位置排序）
        sorted_roles = sorted(guild.roles, key=lambda r: r.position, reverse=True)
        
        # 分頁顯示（每次最多 20 個角色）
        chunks = [sorted_roles[i:i+20] for i in range(0, len(sorted_roles), 20)]
        
        for idx, chunk in enumerate(chunks, 1):
            embed = discord.Embed(
                title=f"🎭 {guild.name} 的角色列表 ({idx}/{len(chunks)})",
                color=discord.Color.blue()
            )
            
            role_list = []
            for role in chunk:
                # 取得角色資訊
                color_hex = f"#{role.color.value:06x}" if role.color.value else "無顏色"
                member_count = len(role.members)
                
                # 標記特殊角色
                markers = []
                if role.name.lower() == "c0xffee":
                    markers.append("⭐")
                if role == guild.default_role:
                    markers.append("👥")
                if role.managed:
                    markers.append("🤖")
                
                marker_str = " ".join(markers)
                role_info = f"**{role.name}** {marker_str}\n`ID: {role.id}` | 成員: {member_count} | 顏色: {color_hex}"
                role_list.append(role_info)
            
            embed.description = "\n\n".join(role_list)
            embed.set_footer(text=f"共 {len(guild.roles)} 個角色 | ⭐=c0xffee 👥=@everyone 🤖=Bot管理")
            
            if idx == 1:
                await interaction.response.send_message(embed=embed, ephemeral=True)
            else:
                await interaction.followup.send(embed=embed, ephemeral=True)

# 簡單的 Bot 設定
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ {bot.user} 已連線")
    print(f"✅ 已連接到 {len(bot.guilds)} 個伺服器")
    
    # 同步指令
    for guild in bot.guilds:
        try:
            await bot.tree.sync(guild=guild)
            print(f"✅ 已同步指令到: {guild.name}")
        except Exception as e:
            print(f"❌ 同步失敗 ({guild.name}): {e}")
    
    print("\n✅ Bot 已就緒！請在 Discord 使用 /showroles")

async def setup():
    await bot.add_cog(DebugCog(bot))

if __name__ == "__main__":
    import asyncio
    
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        print("❌ 找不到 DISCORD_TOKEN")
    else:
        asyncio.run(setup())
        bot.run(token)

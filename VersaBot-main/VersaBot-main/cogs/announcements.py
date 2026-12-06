import discord
from discord.ext import commands

import config


class AutoReactCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return
        if message.channel.id in config.AUTO_REACT_CHANNEL_IDS:
            try:
                await message.add_reaction(config.AUTO_REACT_EMOJI)
            except Exception as e:
                import logging
                logging.error(f"تعذر إضافة التفاعل على الرسالة {message.id}: {e}")


async def setup(bot: commands.Bot):
    await bot.add_cog(AutoReactCog(bot))

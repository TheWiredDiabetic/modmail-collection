import discord
import logging
from discord.ext import commands

# temporary
import random

l = logging.getLogger(__name__)

class UserHubLookup(commands.Cog):
    
    # define bot first and fore-most to prevent 'problems' later...
    def __init__(self, bot):
        self.bot = bot
        
    async def query_user(self, user_id: int):
        # choose a random number, if even return data if odd return nothing
        # this is for the sake of demonstrating a api call
        if random.randint(0, 1) == 0:
            return {
                "user_id": user_id,
                "username": f"User{user_id}",
                "warnings": 0,
                "records": 2
            }
        else: 
            return None
    @commands.Cog.listener()
    async def on_thread_ready(
        self,
        thread,
        creator,
        category,
        inital_message
    ):
        try:
            user_id = thread.id
            data = await self.query_user(user_id)
            if not data:
                reply = discord.Embed(
                    description=f"I couldn't find any owned hub(s) for <@{user_id}>.",
                    colour=discord.Colour.red()
                )
                await thread.send(embed=reply)
                return
            
            reply = discord.Embed(
                title="Additional User Information",
                colour=discord.Colour.green()
            )

            reply.add_field(
                name="Account Status",
                value=data["status"],
                inline=True
            )

            reply.add_field(
                name="Linked Account",
                value=data["linked_account"],
                inline=True
            )

            reply.add_field(
                name="Warnings",
                value=str(data["warnings"]),
                inline=True
            )

            reply.add_field(
                name="Previous Records",
                value=str(data["records"]),
                inline=True
            )

            reply.set_footer(
                text="Retrieved from external database"
            )

            message = thread.genesis_message
            message = await thread.channel.fetch_message(
                message.id
            )
            embeds = list(message.embeds)
            
            if len(embeds) >= 10:
                l.warning(f"Embed limit on thread {thread.id} reached")
                return

            embeds.append(reply)
            await message.edit(embeds=embeds)
        except Exception as e:
            l.exception(f"An error occured looking up recipent: {e}")
            # should the bot reply if it fails to lookup the user? maybe not, but for now it will
            reply = discord.Embed(
                description=f"I wasn't able to lookup the user due to an error!",
                colour=discord.Colour.red()
            )
  
# init cog!          
async def setup(bot):
    await bot.add_cog(UserHubLookup(bot))
            
            

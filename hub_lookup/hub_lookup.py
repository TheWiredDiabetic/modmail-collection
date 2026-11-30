import discord
import logging
import random

from discord.ext import commands

l = logging.getLogger(__name__)


class UserHubLookup(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # Temporary API simulation
    async def query_user(self, user_id: int):
        if random.randint(0, 1) == 0:
            return {
                "user_id": user_id,
                "username": f"User{user_id}",
                "warnings": 0,
                "records": 2
            }

        return None

    # Attach or replace the lookup embed
    async def attach_embed(self, thread, embed):
        channel = thread.channel

        if channel is None:
            l.warning("Thread channel is unavailable.")
            return

        message = await thread.get_genesis_message()

        if message is None:
            l.warning(
                f"Genesis message not found for {thread.id}"
            )
            await channel.send(embed=embed)
            return

        message = await channel.fetch_message(message.id)

        # Remove previous lookup embeds.
        embeds = [
            existing
            for existing in message.embeds
            if existing.title not in (
                "Hub Lookup",
                "Hub Lookup Failed",
                "Additional User Information"
            )
        ]

        if len(embeds) >= 10:
            l.warning(
                f"Embed limit on thread {thread.id} reached"
            )
            await channel.send(embed=embed)
            return

        embeds.append(embed)

        await message.edit(embeds=embeds)

        l.info(
            f"Successfully attached hub lookup to {thread.id}"
        )

    # Trigger when a Modmail ticket is ready
    @commands.Cog.listener()
    async def on_thread_ready(
        self,
        thread,
        creator,
        category,
        initial_message
    ):
        user_id = thread.id

        l.info(f"on_thread_ready triggered for {user_id}")

        try:
            data = await self.query_user(user_id)

            if not data:
                reply = discord.Embed(
                    title="Hub Lookup",
                    description=(
                        f"I couldn't find any owned hub(s) "
                        f"for <@{user_id}>."
                    ),
                    colour=discord.Colour.orange()
                )

            else:
                reply = discord.Embed(
                    title="Additional User Information",
                    colour=discord.Colour.green()
                )

                reply.add_field(
                    name="Username",
                    value=data["username"],
                    inline=True
                )

                reply.add_field(
                    name="User ID",
                    value=str(data["user_id"]),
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

        except Exception:
            l.exception(
                f"An error occurred looking up {user_id}"
            )

            reply = discord.Embed(
                title="Hub Lookup Failed",
                description=(
                    "I wasn't able to look up the user "
                    "due to an internal error."
                ),
                colour=discord.Colour.red()
            )

        reply.set_footer(
            text="Corelia • Hub Lookup"
        )

        try:
            await self.attach_embed(thread, reply)

        except Exception:
            l.exception(
                f"Failed to attach embed to thread {user_id}"
            )


# Initialise cog
async def setup(bot):
    await bot.add_cog(UserHubLookup(bot))

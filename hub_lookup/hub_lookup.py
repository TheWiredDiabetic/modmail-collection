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

    # Append an embed to the original Modmail message
    async def attach_embed(self, thread, embed):
        channel = thread.channel

        if channel is None:
            l.warning("Thread channel is unavailable.")
            return

        # Retrieve the original Modmail information message.
        message = await thread.get_genesis_message()

        if message is None:
            l.warning(
                f"Genesis message not found for {thread.id}"
            )

            await channel.send(embed=embed)
            return

        # Retrieve the latest version of the message.
        message = await channel.fetch_message(message.id)

        # Preserve existing embeds, excluding previous lookup results.
        embeds = [
            existing
            for existing in message.embeds
            if existing.title not in (
                "Hub Lookup",
                "Hub Lookup Failed",
                "Additional User Information"
            )
        ]

        # Check Discord's embed limit.
        if len(embeds) >= 10:
            l.warning(
                f"Embed limit on thread {thread.id} reached"
            )

            await channel.send(embed=embed)
            return

        # Append the new lookup result.
        embeds.append(embed)

        # Update the original Modmail message.
        await message.edit(embeds=embeds)

        l.info(
            f"Successfully attached hub lookup to {thread.id}"
        )
        channel = thread.channel

        if channel is None:
            l.warning("Thread channel is unavailable.")
            return

        # Retrieve the original Modmail information message.
        message = await thread.get_genesis_message()

        if message is None:
            l.warning(
                f"Genesis message not found for {thread.id}"
            )

            await channel.send(embed=embed)
            return

        # Retrieve the latest version of the message.
        message = await channel.fetch_message(message.id)

        # Preserve the existing embeds.
        embeds = list(message.embeds)

        if len(embeds) >= 10:
            l.warning(
                f"Embed limit on thread {thread.id} reached"
            )

            await channel.send(embed=embed)
            return

        # Append our custom embed.
        embeds.append(embed)

        await message.edit(embeds=embeds)

        l.info(
            f"Successfully attached hub lookup to {thread.id}"
        )
        channel = thread.channel

        if channel is None:
            l.warning("Thread channel is unavailable.")
            return

        message = thread.genesis_message

        # Attempt to locate the original message manually
        if message is None:
            async for msg in channel.history(
                limit=20,
                oldest_first=True
            ):
                if msg.author.id != self.bot.user.id:
                    continue

                if any(
                    e.footer
                    and e.footer.text
                    and str(thread.id) in e.footer.text
                    for e in msg.embeds
                ):
                    message = msg
                    break

        # Fall back to a separate message
        if message is None:
            l.warning(
                f"Genesis message not found for {thread.id}"
            )
            await channel.send(embed=embed)
            return

        # Retrieve the latest version of the message
        message = await channel.fetch_message(message.id)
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

    # Trigger when a Modmail ticket is ready
    @commands.Cog.listener()
    async def on_thread_ready(
        self,
        thread,
        creator,
        category,
        initial_message
    ):
        l.info(f"on_thread_ready triggered for {thread.id}")
        user_id = thread.id

        l.info(f"Looking up hub information for {user_id}")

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

                reply.set_footer(
                    text="Retrieved from external database"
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

        try:
            await self.attach_embed(thread, reply)

        except Exception:
            l.exception(
                f"Failed to attach embed to thread {user_id}"
            )


# Initialise cog
async def setup(bot):
    await bot.add_cog(UserHubLookup(bot))

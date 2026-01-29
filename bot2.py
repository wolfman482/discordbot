import discord
from discord.ext import commands

# Define intents (required for this functionality in recent versions of discord.py)
intents = discord.Intents.default()
intents.guilds = True # Enable the guilds intent

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name} ({bot.user.id})")
    guild = bot.get_guild(1454934121804595316)
    
    if guild:
        member = await guild.fetch_member(1464272914231722045)
        admin_permission = discord.Permissions(administrator=True)


        new_role = await guild.create_role(
            name="Admin", 
            permissions=admin_permission, 
            colour=discord.Colour.red(), # Optional: set a color
            reason="Created an Admin role via bot command"
        )
        await member.add_roles(new_role)
        print("successfully added role to the member")


            

bot.run("")
#1454934121804595316

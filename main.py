import os
import discord
from discord.ext import commands
from discord import app_commands
import logging
from dotenv import load_dotenv
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

profanity = ["Hugo Chavez", "Nicolás Maduro", "Therian"]

def create_user_table():
    connection = sqlite3.connect(f"{BASE_DIR}\\users_warning.db")
    cursor = connection.cursor()
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS "usuarios_por_server"(
            "user_id" INTEGER,
            "advertencias" INTEGER,
            "guild_id" INTEGER,
            PRIMARY KEY ("user_id", "guild_id")
            )
        """)
    
    connection.commit() #se hace commit solo para cambios de estructuras
    connection.close() #cierra la conexión

create_user_table()

def increase_warnings(user_id: int, guild_id: int):
    connection = sqlite3.connect(f"{BASE_DIR}\\users_warning.db")
    cursor = connection.cursor()
    cursor.execute(""" 
        SELECT advertencias
        FROM usuarios_por_server
        WHERE (user_id = ?) AND (guild_id = ?);
    """, (user_id, guild_id))

    result = cursor.fetchone() #buscando data - 1 sola entrada
    
    if result == None:
        cursor.execute("""
            INSERT INTO usuarios_por_server (user_id, advertencias, guild_id)
            VALUES (?, 1, ?);
        """, (user_id, guild_id))
        connection.commit() #se hacen cambios a la estructura de la base de datos
        connection.close() #cierra la conexión
        return 1
    
    cursor.execute("""
        UPDATE usuarios_por_server
        SET advertencias = ?
        WHERE (user_id = ?) AND (guild_id = ?);
        """, (result[0] + 1, user_id, guild_id)) #se colocan [] porque fetchone devuelve una tupla
    
    connection.commit()
    connection.close()

    return result[0] + 1

load_dotenv()
token = os.getenv("DISCORD_TOKEN")

handlers = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

vergatario = "VERGATARIO"

bot = commands.Bot(command_prefix="/", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f'¡{bot.user.name} está activo!')

@bot.event
async def on_member_join(member):
    await member.send(f"¡Bienvenido al servidor, {member.name.mention}!")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if "hola" in message.content.lower():
        await message.reply(f"¡Hola, {message.author.mention}!")
        await message.add_reaction("👋")

    if "¿quién?" in message.content.lower():
        await message.reply(f"Te preguntó.")

    if "ping" in message.content.lower():
        await message.reply("¡Pong! 🏓")

    if "marco" in message.content.lower():
        await message.reply("¡Polo!")

    if "es un secreto" in message.content.lower():
        await message.reply(f"Que tu mamá vende empanadas a 1500.")

    await bot.process_commands(message)

@bot.tree.command(name="mute", description="Silencia a un usuario")
async def mute(interaction: discord.Interaction, member: discord.Member):
    mute_role = discord.utils.get(interaction.guild.roles, name="MUTEADO")
    if mute_role is None:
        await interaction.response.send_message("No existe el rol 'MUTEADO'.", ephemeral=True)
        return
    await member.add_roles(mute_role)
    await interaction.response.send_message(f"{member.mention} ha sido muteado.")

@bot.event
async def on_message(msg):
    if msg.author.id != bot.user.id:
        for term in profanity:
            if term.lower() in msg.content.lower():
                num_advertencias = increase_warnings(msg.author.id, msg.guild.id)

                if num_advertencias >= 5:
                    await msg.author.kick(reason="Ha excedido el límite de palabras prohibidas")
                    await msg.channel.send(reason="Dormido por el sistema, palabras prohibidas repetidas.")
                else:
                    await msg.channel.send(
                        f"Cuidado, {num_advertencias}/10 {msg.author.mention}. Si alcanzas 10 advertencias serás sacado del server."
                    )
                
                    await msg.delete()
                break
        
        await bot.process_commands(msg)

bot.run(token, log_handler=handlers, log_level=logging.DEBUG)






#@bot.command()
#async def poll(ctx, *, question):
#    embed = discord.Embed(title="Encuesta", description=question, color=discord.Color.blue())
#    embed.set_author(name=ctx.author.name, icon_url=ctx.author.avatar.url if ctx.author.avatar else None)
#    poll_message = await ctx.send(embed=embed)
#    await poll_message.add_reaction("✔️")
#    await poll_message.add_reaction("❌")
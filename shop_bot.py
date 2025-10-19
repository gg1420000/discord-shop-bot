import discord
from discord.ext import commands
import json
import os

import os
TOKEN = os.getenv("TOKEN")  # replace later with your token
PREFIX = "!"
DATA_FILE = "data.json"

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents)

def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump({"users": {}, "shop": {}}, f)
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

data = load_data()

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

@bot.command()
async def points(ctx):
    user_id = str(ctx.author.id)
    user_points = data["users"].get(user_id, 0)
    await ctx.send(f"💰 {ctx.author.mention}, you have **{user_points} points**.")

@bot.command()
async def shop(ctx):
    if not data["shop"]:
        await ctx.send("🛒 The shop is empty!")
        return
    shop_list = "\n".join([f"**{item}** — {price} points" for item, price in data["shop"].items()])
    await ctx.send(f"🛍️ **Shop Items:**\n{shop_list}")

@bot.command()
async def buy(ctx, *, item: str):
    user_id = str(ctx.author.id)
    item = item.lower()
    if item not in data["shop"]:
        await ctx.send("❌ That item doesn’t exist.")
        return
    price = data["shop"][item]
    user_points = data["users"].get(user_id, 0)
    if user_points < price:
        await ctx.send("💸 You don’t have enough points.")
        return
    data["users"][user_id] = user_points - price
    save_data(data)
    await ctx.send(f"✅ You bought **{item}** for {price} points!")

@bot.command()
@commands.has_permissions(manage_guild=True)
async def additem(ctx, item: str, price: int):
    item = item.lower()
    data["shop"][item] = price
    save_data(data)
    await ctx.send(f"🛠️ Added **{item}** to the shop for {price} points.")

@bot.command()
@commands.has_permissions(manage_guild=True)
async def editprice(ctx, item: str, new_price: int):
    item = item.lower()
    if item not in data["shop"]:
        await ctx.send("❌ Item not found.")
        return
    data["shop"][item] = new_price
    save_data(data)
    await ctx.send(f"✏️ Updated price of **{item}** to {new_price} points.")

@bot.command()
@commands.has_permissions(manage_guild=True)
async def addpoints(ctx, member: discord.Member, amount: int):
    user_id = str(member.id)
    data["users"][user_id] = data["users"].get(user_id, 0) + amount
    save_data(data)
    await ctx.send(f"💰 Added {amount} points to {member.mention}.")

bot.run(TOKEN)


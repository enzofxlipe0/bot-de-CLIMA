
import discord
from discord.ext import commands

import requests
import pyttsx3
import asyncio
import random
import os

from datetime import datetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from google import genai


# ==========================================
# CONFIGURAÇÕES
# ==========================================

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

CHANNEL_ID = 0

MODEL = "gemini-4-hydrogen"

if not TOKEN:
    raise ValueError("Token Discord não encontrado no .env!")

if not GEMINI_API_KEY:
    raise ValueError("Chave Gemini não encontrada no .env!")

gemini_client = genai.Client(
    api_key=GEMINI_API_KEY
)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)

MODEL = "gemini-3.5-flash"

# ==========================================
# CONFIGURAÇÃO DISCORD
# ==========================================

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

bot.remove_command("help")


# ==========================================
# SISTEMA DE VOZ
# ==========================================

engine = pyttsx3.init()

engine.setProperty("rate", 170)
engine.setProperty("volume", 1.0)


def speak(text):
    try:
        engine.say(text)
        engine.runAndWait()

    except Exception as erro:
        print("Erro na voz:", erro)


# ==========================================
# GEMINI AI
# ==========================================

def perguntar_gemini(pergunta):

    try:
        response = gemini_client.models.generate_content(
            model=MODEL,
            contents=pergunta,
            config={
                "system_instruction": (
                    "Você é o Botland, um bot amigável "
                    "do Discord. Responda em português "
                    "brasileiro. Seja educado, criativo "
                    "e claro. Suas respostas devem ser "
                    "adequadas para todas as idades."
                ),
                "max_output_tokens": 800,
                "temperature": 0.7
            }
        )

        return response.text or "Não consegui responder."

    except Exception as erro:
        print("Erro Gemini:", erro)
        return "❌ Tive um problema ao conversar com o Gemini."


# ==========================================
# API DE CURIOSIDADES
# ==========================================

def get_fact():

    url = "https://uselessfacts.jsph.pl/random.json"

    parametros = {
        "language": "en"
    }

    try:
        response = requests.get(
            url,
            params=parametros,
            timeout=10
        )

        if response.status_code != 200:
            return None

        dados = response.json()

        print("Curiosidade:", dados)

        return dados.get("text")

    except (requests.RequestException, ValueError) as erro:
        print("Erro na API de curiosidades:", erro)
        return None


# ==========================================
# GEOCODIFICAÇÃO
# ==========================================

def buscar_cidade(nome_cidade):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    parametros = {
        "name": nome_cidade,
        "count": 1,
        "language": "pt",
        "format": "json"
    }

    try:
        response = requests.get(
            url,
            params=parametros,
            timeout=10
        )

        if response.status_code != 200:
            return None

        dados = response.json()

        resultados = dados.get("results", [])

        if not resultados:
            return None

        cidade = resultados[0]

        return {
            "nome": cidade["name"],
            "pais": cidade.get("country", "Desconhecido"),
            "latitude": cidade["latitude"],
            "longitude": cidade["longitude"]
        }

    except (requests.RequestException, ValueError, KeyError) as erro:
        print("Erro na geocodificação:", erro)
        return None


# ==========================================
# CLIMA ATUAL
# ==========================================

def buscar_clima(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    parametros = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "is_day,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "auto"
    }

    try:
        response = requests.get(
            url,
            params=parametros,
            timeout=15
        )

        if response.status_code != 200:
            return None

        dados = response.json()

        return dados.get("current")

    except (requests.RequestException, ValueError) as erro:
        print("Erro no clima:", erro)
        return None


# ==========================================
# PREVISÃO DE 7 DIAS
# ==========================================

def buscar_previsao(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    parametros = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max,"
            "weather_code"
        ),
        "forecast_days": 7,
        "timezone": "auto"
    }

    try:
        response = requests.get(
            url,
            params=parametros,
            timeout=15
        )

        if response.status_code != 200:
            return None

        dados = response.json()

        return dados.get("daily")

    except (requests.RequestException, ValueError) as erro:
        print("Erro na previsão:", erro)
        return None


# ==========================================
# DESCRIÇÃO DO TEMPO
# ==========================================

def descricao_clima(codigo):

    descricoes = {
        0: "Céu limpo ☀️",
        1: "Predominantemente limpo 🌤️",
        2: "Parcialmente nublado ⛅",
        3: "Nublado ☁️",
        45: "Nevoeiro 🌫️",
        48: "Nevoeiro com geada 🌫️",
        51: "Garoa fraca 🌦️",
        53: "Garoa moderada 🌦️",
        55: "Garoa intensa 🌧️",
        56: "Garoa congelante fraca 🌧️",
        57: "Garoa congelante intensa 🌧️",
        61: "Chuva fraca 🌧️",
        63: "Chuva moderada 🌧️",
        65: "Chuva forte 🌧️",
        66: "Chuva congelante fraca 🌧️",
        67: "Chuva congelante forte 🌧️",
        71: "Neve fraca ❄️",
        73: "Neve moderada ❄️",
        75: "Neve forte ❄️",
        77: "Grãos de neve ❄️",
        80: "Pancadas de chuva 🌦️",
        81: "Pancadas moderadas 🌧️",
        82: "Pancadas fortes ⛈️",
        85: "Pancadas de neve ❄️",
        86: "Pancadas fortes de neve ❄️",
        95: "Trovoada ⛈️",
        96: "Trovoada com granizo 🌩️",
        99: "Trovoada forte com granizo 🌩️"
    }

    return descricoes.get(
        codigo,
        "Condição desconhecida"
    )


# ==========================================
# EVENTO DE CONEXÃO
# ==========================================

mensagem_enviada = False


@bot.event
async def on_ready():

    global mensagem_enviada

    print("==============================")
    print("BOTLAND CONECTADO!")
    print("Nome:", bot.user)
    print("Servidores:", len(bot.guilds))
    print("==============================")

    if CHANNEL_ID != 0 and not mensagem_enviada:

        try:
            canal = bot.get_channel(CHANNEL_ID)

            if canal is None:
                canal = await bot.fetch_channel(CHANNEL_ID)

            await canal.send(
                "Oi! Eu sou o Botland 🤖\n"
                "Se quiser saber sobre meus comandos, "
                "digite !help"
            )

            mensagem_enviada = True

        except Exception as erro:
            print("Erro na mensagem de boas-vindas:", erro)


# ==========================================
# !START
# ==========================================

@bot.command()
async def start(ctx):

    await ctx.send(
        "🚀 Olá! Seja bem-vindo!\n"
        "Eu sou o Botland!\n"
        "Digite !help para conhecer meus comandos."
    )


# ==========================================
# !HELLO
# ==========================================

@bot.command()
async def hello(ctx):

    await ctx.send(
        "Olá, " + ctx.author.mention + "! 😃"
    )


# ==========================================
# !PING
# ==========================================

@bot.command()
async def ping(ctx):

    latencia = round(bot.latency * 1000)

    await ctx.send(
        "🏓 Pong! Minha latência é de "
        + str(latencia) + " ms."
    )


# ==========================================
# !FACT
# ==========================================

@bot.command()
async def fact(ctx):

    await ctx.send("🔎 Procurando uma curiosidade...")

    loop = asyncio.get_running_loop()

    fato = await loop.run_in_executor(
        None,
        get_fact
    )

    if fato:

        await ctx.send(
            "🧠 **Você sabia?**\n" + fato
        )

        await loop.run_in_executor(
            None,
            speak,
            fato
        )

    else:
        await ctx.send(
            "❌ Não consegui buscar uma curiosidade."
        )


# ==========================================
# !ASK
# ==========================================

# Função auxiliar do Gemini (não é comando Discord)
async def perguntar_gemini(pergunta):

    for tentativa in range(3):
        try:
            resposta = await asyncio.get_running_loop().run_in_executor(
                None,
                lambda: client.models.generate_content(
                    model=MODEL,
                    contents=pergunta
                )
            )

            return resposta.text

        except Exception as erro:
            mensagem = str(erro)

            if "503" in mensagem or "UNAVAILABLE" in mensagem:

                if tentativa < 2:
                    await asyncio.sleep(3 * (tentativa + 1))
                    continue

                return "O Gemini está muito ocupado. Tente novamente daqui a pouco!"

            print("Erro Gemini:", erro)

            return "Ocorreu um erro ao conversar com o Gemini."

    return "Não consegui obter uma resposta."


# Comando verdadeiro do Discord
@bot.command()
@commands.cooldown(1, 3, commands.BucketType.user)
async def ask(ctx, *, pergunta=None):

    if not pergunta:
        await ctx.send(
            "❓ Faça uma pergunta!\n"
            "Exemplo: !ask Como funciona um tornado?"
        )
        return

    mensagem = await ctx.send("🧠 O Botland está pensando...")

    resposta = await perguntar_gemini(pergunta)

    await mensagem.delete()

    for i in range(0, len(resposta), 1900):
        await ctx.send(resposta[i:i + 1900])


# ==========================================
# !WEATHER
# ==========================================

@bot.command()
@commands.cooldown(1, 5, commands.BucketType.user)
async def weather(ctx, *, cidade=None):

    if not cidade:
        await ctx.send(
            "🌦️ Informe uma cidade!\n"
            "Exemplo: !weather São Paulo"
        )
        return

    mensagem = await ctx.send(
        "🌍 Procurando informações meteorológicas..."
    )

    loop = asyncio.get_running_loop()

    local = await loop.run_in_executor(
        None,
        buscar_cidade,
        cidade
    )

    if not local:
        await mensagem.edit(
            content="❌ Não encontrei essa cidade!"
        )
        return

    clima = await loop.run_in_executor(
        None,
        buscar_clima,
        local["latitude"],
        local["longitude"]
    )

    if not clima:
        await mensagem.edit(
            content="❌ Não consegui consultar o clima."
        )
        return

    embed = discord.Embed(
        title="🌦️ Clima atual - Botland",
        description=(
            f"📍 {local['nome']}, {local['pais']}"
        ),
        color=discord.Color.blue()
    )

    embed.add_field(
        name="🌡️ Temperatura",
        value=f"{clima['temperature_2m']} °C",
        inline=True
    )

    embed.add_field(
        name="🌤️ Condição",
        value=descricao_clima(clima["weather_code"]),
        inline=True
    )

    embed.add_field(
        name="🤔 Sensação térmica",
        value=f"{clima['apparent_temperature']} °C",
        inline=True
    )

    embed.add_field(
        name="💧 Umidade",
        value=f"{clima['relative_humidity_2m']}%",
        inline=True
    )

    embed.add_field(
        name="💨 Vento",
        value=f"{clima['wind_speed_10m']} km/h",
        inline=True
    )

    embed.add_field(
        name="🌧️ Precipitação",
        value=f"{clima['precipitation']} mm",
        inline=True
    )

    embed.set_footer(
        text="Dados: Open-Meteo"
    )

    await mensagem.edit(
        content=None,
        embed=embed
    )


# ==========================================
# !FORECAST
# ==========================================

@bot.command()
@commands.cooldown(1, 5, commands.BucketType.user)
async def forecast(ctx, *, cidade=None):

    if not cidade:
        await ctx.send(
            "🌦️ Informe uma cidade!\n"
            "Exemplo: !forecast São Paulo"
        )
        return

    mensagem = await ctx.send(
        "🔎 Buscando previsão dos próximos 7 dias..."
    )

    loop = asyncio.get_running_loop()

    # Encontrar cidade
    local = await loop.run_in_executor(
        None,
        buscar_cidade,
        cidade
    )

    if not local:
        await mensagem.edit(
            content="❌ Não encontrei essa cidade!"
        )
        return

    # Buscar previsão
    previsao = await loop.run_in_executor(
        None,
        buscar_previsao,
        local["latitude"],
        local["longitude"]
    )

    if not previsao:
        await mensagem.edit(
            content="❌ Não consegui consultar a previsão."
        )
        return

    # Verificar se os dados estão completos
    campos = [
        "time",
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_probability_max",
        "weather_code"
    ]

    if any(campo not in previsao for campo in campos):
        await mensagem.edit(
            content="❌ A API não retornou todos os dados."
        )
        return

    embed = discord.Embed(
        title="📅 Previsão para 7 dias",
        description=(
            f"📍 {local['nome']}, {local['pais']}"
        ),
        color=discord.Color.blue()
    )

    dias_semana = [
        "Segunda-feira",
        "Terça-feira",
        "Quarta-feira",
        "Quinta-feira",
        "Sexta-feira",
        "Sábado",
        "Domingo"
    ]

    for i in range(7):

        data = datetime.strptime(
            previsao["time"][i],
            "%Y-%m-%d"
        )

        dia = dias_semana[data.weekday()]

        maxima = previsao["temperature_2m_max"][i]
        minima = previsao["temperature_2m_min"][i]

        chuva = previsao["precipitation_probability_max"][i]

        codigo = previsao["weather_code"][i]

        descricao = descricao_clima(codigo)

        if chuva is None:
            chuva_texto = "Não disponível"
        else:
            chuva_texto = str(chuva) + "%"

        embed.add_field(
            name=(
                f"📆 {dia} - "
                f"{data.strftime('%d/%m')}"
            ),
            value=(
                f"{descricao}\n"
                f"🌡️ Máxima: **{maxima} °C**\n"
                f"❄️ Mínima: **{minima} °C**\n"
                f"🌧️ Chance de chuva: **{chuva_texto}**"
            ),
            inline=False
        )

    embed.set_footer(
        text="Previsão meteorológica: Open-Meteo"
    )

    await mensagem.edit(
        content=None,
        embed=embed
    )


# ==========================================
# !ROLL
# ==========================================

@bot.command()
async def roll(ctx):

    numero = random.randint(1, 100)

    await ctx.send(
        f"🎲 Você sorteou o número **{numero}**!"
    )


# ==========================================
# !COIN
# ==========================================

@bot.command()
async def coin(ctx):

    resultado = random.choice([
        "Cara",
        "Coroa"
    ])

    await ctx.send(
        f"🪙 A moeda caiu em **{resultado}**!"
    )


# ==========================================
# !8BALL
# ==========================================

@bot.command(name="8ball")
async def eightball(ctx, *, pergunta=None):

    if not pergunta:
        await ctx.send(
            "❓ Você precisa fazer uma pergunta!\n"
            "Exemplo: !8ball Vou conseguir?"
        )
        return

    respostas = [
        "Com certeza! 😃",
        "Provavelmente sim!",
        "Não tenho certeza...",
        "Talvez! 🤔",
        "Acho que não.",
        "Definitivamente não!",
        "O futuro é misterioso...",
        "Pergunte novamente mais tarde."
    ]

    resposta = random.choice(respostas)

    await ctx.send(
        f"🎱 **Pergunta:** {pergunta}\n"
        f"**Resposta:** {resposta}"
    )


# ==========================================
# !TIME
# ==========================================

@bot.command()
async def time(ctx):

    horario = datetime.now(
        ZoneInfo("America/Sao_Paulo")
    )

    await ctx.send(
        "🕒 Horário de Brasília: **"
        + horario.strftime("%H:%M:%S")
        + "**"
    )


# ==========================================
# !ABOUT
# ==========================================

@bot.command()
async def about(ctx):

    await ctx.send(
        "🤖 **Sobre o Botland**\n\n"
        "📚 Linguagem: Python\n"
        "🧠 IA: Google Gemini\n"
        "🔊 Voz: pyttsx3\n"
        "🌐 Curiosidades: Useless Facts\n"
        "🌦️ Meteorologia: Open-Meteo\n"
        "⚙️ Servidores: "
        + str(len(bot.guilds))
    )


# ==========================================
# !HELP
# ==========================================

@bot.command()
async def help(ctx):

    embed = discord.Embed(
        title="🤖 Botland - Central de Comandos",
        description="Confira tudo o que posso fazer!",
        color=discord.Color.green()
    )

    embed.add_field(
        name="📌 Básicos",
        value=(
            "`!start` - Boas-vindas\n"
            "`!hello` - Saudação\n"
            "`!ping` - Latência\n"
            "`!about` - Sobre o bot"
        ),
        inline=False
    )

    embed.add_field(
        name="🎮 Diversão",
        value=(
            "`!roll` - Número aleatório\n"
            "`!coin` - Cara ou coroa\n"
            "`!8ball pergunta` - Responde perguntas"
        ),
        inline=False
    )

    embed.add_field(
        name="🧠 Inteligência Artificial",
        value=(
            "`!ask pergunta` - Conversa com Gemini\n"
            "`!fact` - Curiosidade com voz"
        ),
        inline=False
    )

    embed.add_field(
        name="🌦️ Meteorologia",
        value=(
            "`!weather cidade` - Clima atual\n"
            "`!forecast cidade` - Previsão de 7 dias"
        ),
        inline=False
    )

    embed.add_field(
        name="⏰ Utilidades",
        value="`!time` - Horário de Brasília",
        inline=False
    )

    embed.set_footer(
        text="Botland 2.3 | Desenvolvido em Python"
    )

    await ctx.send(embed=embed)


# ==========================================
# TRATAMENTO DE ERROS
# ==========================================

@bot.event
async def on_command_error(ctx, error):

    if isinstance(error, commands.CommandNotFound):

        await ctx.send(
            "❌ Comando não encontrado! Use !help."
        )

    elif isinstance(error, commands.MissingRequiredArgument):

        await ctx.send(
            "⚠️ Está faltando um argumento!"
        )

    elif isinstance(error, commands.CommandOnCooldown):

        await ctx.send(
            "⏳ Aguarde um pouco antes de tentar novamente."
        )

    else:

        print("Erro:", repr(error))

        await ctx.send(
            "❌ Ocorreu um erro ao executar o comando."
        )


# ==========================================
# INICIAR BOT
# ==========================================

print("Iniciando Botland...")

bot.run(TOKEN)

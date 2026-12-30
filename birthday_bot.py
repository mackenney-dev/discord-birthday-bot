import discord
from discord import app_commands
from discord.ext import commands, tasks
import json
import datetime
import asyncio
import os

class BirthdayBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        
        super().__init__(command_prefix="!", intents=intents)
        self.birthdays = {}
        self.load_birthdays()
        self.shutdown_event = asyncio.Event()
        
    def load_birthdays(self):
        """Load birthdays from config.json"""
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                self.birthdays = config.get('birthdays', {})
        except FileNotFoundError:
            self.birthdays = {}
    
    def save_birthdays(self):
        """Save birthdays to config.json"""
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
        except FileNotFoundError:
            config = {}
        
        config['birthdays'] = self.birthdays
        
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=4)
    
    async def setup_hook(self):
        """Setup hook for bot initialization"""
        await self.add_cog(BirthdayCommands(self))
        self.check_birthdays.start()
        
        # Sync commands to Discord
        print("Syncing slash commands...")
        await self.tree.sync()
        print("Slash commands synced!")
    
    async def shutdown_bot(self):
        """Gracefully shutdown the bot"""
        print("\n🛑 Shutting down bot...")
        self.shutdown_event.set()
        await self.close()
    
    @tasks.loop(time=datetime.time(hour=10, tzinfo=datetime.datetime.now().astimezone().tzinfo))
    async def check_birthdays(self):
        """Check for birthdays every day at 10:00 AM"""
        await self.check_today_birthdays()
    
    @check_birthdays.before_loop
    async def before_check_birthdays(self):
        """Wait until the bot knows its servers and members"""
        await self.wait_until_ready()
    
    async def check_today_birthdays(self):
        """Check if today is someone's birthday and send notification"""
        today = datetime.datetime.now()
        current_date = f"{today.day:02d}/{today.month:02d}"
        
        for user_id, birthday_data in self.birthdays.items():
            if birthday_data['date'] == current_date:
                # Calculate age
                try:
                    birth_year = int(birthday_data['full_date'].split('/')[2])
                    age = today.year - birth_year
                except (ValueError, IndexError):
                    age = "??"
                
                # Find the guild (server) where this user is
                for guild in self.guilds:
                    member = guild.get_member(int(user_id))
                    if member:
                        # Look for the birthday channel specifically
                        birthday_channel = None
                        for channel in guild.text_channels:
                            if "birthday" in channel.name.lower() or "🎂" in channel.name:
                                birthday_channel = channel
                                break
                        
                        # If no birthday channel found, use the first available channel
                        if not birthday_channel:
                            for channel in guild.text_channels:
                                if channel.permissions_for(guild.me).send_messages:
                                    birthday_channel = channel
                                    break
                        
                        if birthday_channel:
                            # Create a more festive birthday message
                            birthday_messages = [
                                f"🎉 **¡HEY!!!** @everyone **ES EL CUMPLEAÑOS DE** {member.mention} **Y CUMPLE {age} AÑOS!!!** 🎉",
                                f"🎂 **¡FELICIDADES!!!** @everyone **HOY ES EL CUMPLEAÑOS DE** {member.mention} **Y CUMPLE {age} AÑOS!!!** 🎂",
                                f"🎊 **¡WOOOOW!!!** @everyone **ES EL CUMPLEAÑOS DE** {member.mention} **Y CUMPLE {age} AÑOS!!!** 🎊",
                                f"🎈 **¡INCREÍBLE!!!** @everyone **HOY CUMPLE AÑOS** {member.mention} **Y CUMPLE {age} AÑOS!!!** 🎈"
                            ]
                            
                            import random
                            message = random.choice(birthday_messages)
                            await birthday_channel.send(message)
                        break

class BirthdayCommands(commands.Cog):
    def __init__(self, bot: BirthdayBot):
        self.bot = bot
    
    @app_commands.command(name="mkbd", description="Birthday bot commands")
    @app_commands.describe(
        action="The action to perform"
    )
    @app_commands.choices(action=[
        app_commands.Choice(name="set", value="set"),
        app_commands.Choice(name="nextbd", value="nextbd"),
        app_commands.Choice(name="editbd", value="editbd"),
        app_commands.Choice(name="deletebd", value="deletebd"),
        app_commands.Choice(name="test", value="test"),
        app_commands.Choice(name="help", value="help")
    ])
    async def mkbd(self, interaction: discord.Interaction, action: str):
        """Main birthday bot command"""
        if action == "set":
            await self.set_birthday_modal(interaction)
        elif action == "nextbd":
            await self.show_next_birthdays(interaction)
        elif action == "deletebd":
            await self.delete_birthday(interaction)
        elif action == "editbd":
            await self.edit_birthday_modal(interaction)
        elif action == "test":
            await self.test_bot(interaction)
        elif action == "help":
            await self.show_help(interaction)
    
    async def set_birthday_modal(self, interaction: discord.Interaction):
        """Show modal to set birthday"""
        user_id = str(interaction.user.id)
        if user_id in self.bot.birthdays:
            embed = discord.Embed(
                title="❌ Ya tienes un cumpleaños guardado",
                description="Ya tienes un cumpleaños guardado. Usa `/mkbd editbd` para modificarlo o `/mkbd deletebd` para eliminarlo.",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)
            return
        
        modal = BirthdayModal(self.bot)
        await interaction.response.send_modal(modal)
    
    async def delete_birthday(self, interaction: discord.Interaction):
        """Delete user's birthday"""
        user_id = str(interaction.user.id)
        if user_id not in self.bot.birthdays:
            embed = discord.Embed(
                title="❌ No tienes cumpleaños guardado",
                description="No tienes un cumpleaños guardado para eliminar.",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)
            return
        
        # Get birthday info before deleting
        birthday_data = self.bot.birthdays[user_id]
        del self.bot.birthdays[user_id]
        self.bot.save_birthdays()
        
        embed = discord.Embed(
            title="✅ Cumpleaños Eliminado",
            description=f"Tu cumpleaños ({birthday_data['full_date']}) ha sido eliminado.",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed, ephemeral=False)
    
    async def edit_birthday_modal(self, interaction: discord.Interaction):
        """Show modal to edit birthday"""
        user_id = str(interaction.user.id)
        if user_id not in self.bot.birthdays:
            embed = discord.Embed(
                title="❌ No tienes cumpleaños guardado",
                description="No tienes un cumpleaños guardado para editar. Usa `/mkbd set` para agregar uno.",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)
            return
        
        modal = EditBirthdayModal(self.bot)
        await interaction.response.send_modal(modal)
    
    async def test_bot(self, interaction: discord.Interaction):
        """Test command to verify bot is working"""
        # Defer the response for 1 second
        await interaction.response.defer(thinking=True)
        
        # Wait 1 second
        await asyncio.sleep(1)
        
        # Send test message
        embed = discord.Embed(
            title="🤖 Bot Test",
            description="¡El bot está funcionando correctamente!",
            color=discord.Color.green()
        )
        embed.add_field(
            name="✅ Status",
            value="Bot online y respondiendo comandos",
            inline=False
        )
        embed.add_field(
            name="⏱️ Response Time",
            value="1 segundo",
            inline=False
        )
        embed.set_footer(text="Test completado exitosamente")
        
        await interaction.followup.send(embed=embed, ephemeral=False)
    
    async def show_next_birthdays(self, interaction: discord.Interaction):
        """Show upcoming birthdays"""
        if not self.bot.birthdays:
            await interaction.response.send_message("No hay cumpleaños guardados aún.", ephemeral=False)
            return
        
        # Sort birthdays by next occurrence
        today = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        sorted_birthdays = []
        
        for user_id, birthday_data in self.bot.birthdays.items():
            day, month = map(int, birthday_data['date'].split('/'))
            birthday_date = datetime.datetime(today.year, month, day)
            
            # If birthday has passed this year, calculate for next year
            if birthday_date < today:
                birthday_date = datetime.datetime(today.year + 1, month, day)
            
            days_until = (birthday_date - today).days
            sorted_birthdays.append((user_id, birthday_data, days_until))
        
        # Sort by days until birthday
        sorted_birthdays.sort(key=lambda x: x[2])
        
        # Create embed
        embed = discord.Embed(
            title="🎂 Próximos Cumpleaños",
            color=discord.Color.pink()
        )
        
        for i, (user_id, birthday_data, days_until) in enumerate(sorted_birthdays):
            user = self.bot.get_user(int(user_id))
            username = user.display_name if user else f"Usuario {user_id}"
            
            # Add arrow for next birthday
            arrow = " <--- Próximo" if i == 0 else ""
            
            if days_until == 0:
                time_text = "¡HOY!"
            elif days_until == 1:
                time_text = "¡MAÑANA!"
            else:
                time_text = f"en {days_until} días"
            
            embed.add_field(
                name=f"{username}{arrow}",
                value=f"📅 {birthday_data['date']} - {time_text}",
                inline=False
            )
        
        await interaction.response.send_message(embed=embed, ephemeral=False)
    
    async def show_help(self, interaction: discord.Interaction):
        """Show comprehensive help for the bot"""
        embed = discord.Embed(
            title="🎂 Bot de Cumpleaños - Ayuda Completa",
            description="¡Bienvenido al bot de cumpleaños! Aquí tienes toda la información que necesitas para usar el bot.",
            color=discord.Color.blue()
        )
        
        # Commands section
        embed.add_field(
            name="📋 Comandos Disponibles",
            value="Aquí están todos los comandos que puedes usar:",
            inline=False
        )
        
        embed.add_field(
            name="🎯 `/mkbd set`",
            value="**¿Qué hace?** Guarda tu cumpleaños en el sistema\n"
                  "**Cómo usar:** Te abrirá una ventana donde debes escribir tu fecha de nacimiento\n"
                  "**Formato:** DD/MM/YYYY (ejemplo: 25/12/1990)\n"
                  "**Nota:** Solo puedes tener un cumpleaños guardado por usuario",
            inline=False
        )
        
        embed.add_field(
            name="📅 `/mkbd nextbd`",
            value="**¿Qué hace?** Muestra todos los cumpleaños guardados\n"
                  "**Qué verás:** Lista ordenada por proximidad, con días restantes\n"
                  "**Flecha:** <--- Próximo indica el siguiente cumpleaños\n"
                  "**Información:** Fecha, tiempo restante (¡HOY!, ¡MAÑANA!, en X días)",
            inline=False
        )
        
        embed.add_field(
            name="✏️ `/mkbd editbd`",
            value="**¿Qué hace?** Te permite cambiar tu cumpleaños guardado\n"
                  "**Cuándo usar:** Si te equivocaste al poner tu fecha o quieres cambiarla\n"
                  "**Requisito:** Debes tener un cumpleaños guardado previamente\n"
                  "**Formato:** DD/MM/YYYY (ejemplo: 15/03/1995)",
            inline=False
        )
        
        embed.add_field(
            name="🗑️ `/mkbd deletebd`",
            value="**¿Qué hace?** Elimina tu cumpleaños del sistema\n"
                  "**Cuándo usar:** Si ya no quieres que el bot te felicite\n"
                  "**Requisito:** Debes tener un cumpleaños guardado\n"
                  "**Confirmación:** Te mostrará qué fecha se eliminó",
            inline=False
        )
        
        embed.add_field(
            name="🤖 `/mkbd test`",
            value="**¿Qué hace?** Verifica que el bot esté funcionando correctamente\n"
                  "**Respuesta:** Te contesta después de 1 segundo\n"
                  "**Uso:** Para comprobar que el bot está online y respondiendo",
            inline=False
        )
        
        embed.add_field(
            name="❓ `/mkbd help`",
            value="**¿Qué hace?** Muestra esta ayuda completa\n"
                  "**Contenido:** Explicación de todos los comandos y funcionalidades\n"
                  "**Uso:** Cuando necesites recordar cómo usar el bot",
            inline=False
        )
        
        # Features section
        embed.add_field(
            name="🎉 Funcionalidades Automáticas",
            value="El bot hace estas cosas automáticamente:",
            inline=False
        )
        
        embed.add_field(
            name="⏰ Notificaciones Diarias",
            value="**Horario:** Todos los días a las 10:00 AM\n"
                  "**Qué hace:** Revisa si es el cumpleaños de alguien\n"
                  "**Si encuentra:** Envía un mensaje festivo mencionando a todos\n"
                  "**Canal:** Busca un canal llamado 'birthday' o '🎂-birthdays'",
            inline=False
        )
        
        embed.add_field(
            name="🎊 Mensajes de Cumpleaños",
            value="**Contenido:** Mensajes festivos y divertidos\n"
                  "**Menciones:** @everyone para que todos se enteren\n"
                  "**Edad:** Calcula y muestra la edad que cumple la persona\n"
                  "**Variedad:** Diferentes mensajes cada vez para más diversión",
            inline=False
        )
        
        embed.add_field(
            name="💾 Guardado Permanente",
            value="**Almacenamiento:** Tu cumpleaños se guarda en un archivo\n"
                  "**Persistencia:** No se pierde aunque el bot se reinicie\n"
                  "**Seguridad:** Solo guarda tu ID de Discord y fecha de nacimiento\n"
                  "**Privacidad:** No se comparte con nadie más",
            inline=False
        )
        
        # Tips section
        embed.add_field(
            name="💡 Consejos de Uso",
            value="**Para empezar:** Usa `/mkbd set` para guardar tu cumpleaños\n"
                  "**Para ver cumpleaños:** Usa `/mkbd nextbd` para ver la lista\n"
                  "**Para cambios:** Usa `/mkbd editbd` si necesitas corregir algo\n"
                  "**Para eliminar:** Usa `/mkbd deletebd` si ya no quieres participar\n"
                  "**Para probar:** Usa `/mkbd test` para verificar que funciona",
            inline=False
        )
        
        embed.add_field(
            name="🔧 Información Técnica",
            value="**Comandos públicos:** Todos los mensajes son visibles para todos\n"
                  "**Menciones:** Funcionan aunque cambies tu nombre de usuario\n"
                  "**Formato de fecha:** DD/MM/YYYY (día/mes/año)\n"
                  "**Zona horaria:** Usa la hora del servidor donde está el bot",
            inline=False
        )
        
        embed.set_footer(text="¡Disfruta celebrando los cumpleaños con tu comunidad! 🎂✨")
        
        await interaction.response.send_message(embed=embed, ephemeral=False)

class BirthdayModal(discord.ui.Modal, title="Establecer Cumpleaños"):
    def __init__(self, bot: BirthdayBot):
        super().__init__()
        self.bot = bot
    
    birthday = discord.ui.TextInput(
        label="Tu cumpleaños (DD/MM/YYYY)",
        placeholder="Ejemplo: 25/12/1990",
        min_length=10,
        max_length=10,
        required=True
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            # Validate date format
            date_parts = self.birthday.value.split('/')
            if len(date_parts) != 3:
                raise ValueError("Formato incorrecto")
            
            day, month, year = map(int, date_parts)
            
            # Validate date
            datetime.datetime(year, month, day)
            
            # Save birthday
            user_id = str(interaction.user.id)
            self.bot.birthdays[user_id] = {
                'date': f"{day:02d}/{month:02d}",
                'full_date': self.birthday.value,
                'username': interaction.user.display_name
            }
            
            self.bot.save_birthdays()
            
            embed = discord.Embed(
                title="✅ Cumpleaños Guardado",
                description=f"Tu cumpleaños ha sido guardado: **{self.birthday.value}**",
                color=discord.Color.green()
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=False)
            
        except ValueError as e:
            embed = discord.Embed(
                title="❌ Error",
                description="Por favor, usa el formato DD/MM/YYYY (ejemplo: 25/12/1990)",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)

class EditBirthdayModal(discord.ui.Modal, title="Editar Cumpleaños"):
    def __init__(self, bot: BirthdayBot):
        super().__init__()
        self.bot = bot
    
    birthday = discord.ui.TextInput(
        label="Tu nuevo cumpleaños (DD/MM/YYYY)",
        placeholder="Ejemplo: 25/12/1990",
        min_length=10,
        max_length=10,
        required=True
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            # Validate date format
            date_parts = self.birthday.value.split('/')
            if len(date_parts) != 3:
                raise ValueError("Formato incorrecto")
            
            day, month, year = map(int, date_parts)
            
            # Validate date
            datetime.datetime(year, month, day)
            
            # Update birthday
            user_id = str(interaction.user.id)
            old_birthday = self.bot.birthdays[user_id]['full_date']
            self.bot.birthdays[user_id] = {
                'date': f"{day:02d}/{month:02d}",
                'full_date': self.birthday.value,
                'username': interaction.user.display_name
            }
            
            self.bot.save_birthdays()
            
            embed = discord.Embed(
                title="✅ Cumpleaños Actualizado",
                description=f"Tu cumpleaños ha sido actualizado de **{old_birthday}** a **{self.birthday.value}**",
                color=discord.Color.green()
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=False)
            
        except ValueError as e:
            embed = discord.Embed(
                title="❌ Error",
                description="Por favor, usa el formato DD/MM/YYYY (ejemplo: 25/12/1990)",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=False)

def main():
    # Load bot token from environment variable or config.json
    token = os.getenv('DISCORD_TOKEN')
    
    if not token:
        # Fallback to config.json for local development
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                token = config.get('token')
        except FileNotFoundError:
            print("Error: No bot token found. Please set DISCORD_TOKEN environment variable or create config.json with your bot token.")
            return
    
    if token == "YOUR_BOT_TOKEN_HERE":
        print("Error: Please replace 'YOUR_BOT_TOKEN_HERE' with your actual bot token.")
        return
    
    # Create and run bot
    bot = BirthdayBot()
    
    @bot.event
    async def on_ready():
        print(f'{bot.user} has connected to Discord!')
        print(f'Bot is in {len(bot.guilds)} guild(s)')
        print("\n🤖 Bot is now online! Type 'off' in the terminal to shut down the bot.")
        
        # Sync commands to all guilds
        print("Syncing slash commands to all guilds...")
        for guild in bot.guilds:
            try:
                bot.tree.copy_global_to(guild=guild)
                await bot.tree.sync(guild=guild)
                print(f"Commands synced to guild: {guild.name}")
            except Exception as e:
                print(f"Failed to sync to guild {guild.name}: {e}")
        
        # Start the terminal input listener
        asyncio.create_task(terminal_input_listener(bot))
    
    # Start the bot
    try:
        bot.run(token)
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user (Ctrl+C)")

async def terminal_input_listener(bot):
    """Listen for terminal input to shut down the bot"""
    loop = asyncio.get_event_loop()
    
    while not bot.shutdown_event.is_set():
        try:
            # Use asyncio to wait for input without blocking
            user_input = await loop.run_in_executor(None, input)
            
            if user_input.lower().strip() == 'off':
                await bot.shutdown_bot()
                break
            elif user_input.lower().strip() == 'help':
                print("\n📋 Available commands:")
                print("- 'off': Shut down the bot")
                print("- 'help': Show this help message")
                print("- 'status': Show bot status")
                print("- 'sync': Sync slash commands to Discord")
            elif user_input.lower().strip() == 'status':
                print(f"\n🤖 Bot Status:")
                print(f"- Connected: {bot.is_ready()}")
                print(f"- Guilds: {len(bot.guilds)}")
                print(f"- Users: {len(bot.users)}")
                print(f"- Birthday entries: {len(bot.birthdays)}")
            elif user_input.lower().strip() == 'sync':
                print("\n🔄 Syncing slash commands...")
                for guild in bot.guilds:
                    try:
                        bot.tree.copy_global_to(guild=guild)
                        await bot.tree.sync(guild=guild)
                        print(f"✅ Commands synced to guild: {guild.name}")
                    except Exception as e:
                        print(f"❌ Failed to sync to guild {guild.name}: {e}")
            else:
                print(f"Unknown command: '{user_input}'. Type 'help' for available commands.")
                
        except (EOFError, KeyboardInterrupt):
            break
        except Exception as e:
            print(f"Error reading input: {e}")
            break

if __name__ == "__main__":
    main()

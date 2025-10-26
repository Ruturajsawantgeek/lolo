"""
Telegram Video Sharing Bot Implementation
"""
import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from telegram.constants import ParseMode
from config import config
from video_manager import VideoManager

logger = logging.getLogger(__name__)

class VideoBot:
    """Main Telegram Video Bot class"""
    
    def __init__(self):
        self.video_manager = VideoManager(config.METADATA_FILE)
        self.application = Application.builder().token(config.BOT_TOKEN).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup bot command and message handlers"""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("upload", self.upload_command))
        self.application.add_handler(CommandHandler("list", self.list_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        
        # Message handlers
        self.application.add_handler(MessageHandler(filters.VIDEO, self.handle_video))
        
        # Callback query handler for inline keyboards
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_message = (
            "🍀 Welcome to Video Sharing Bot!\n\n"
            "This bot helps you store and retrieve videos using Telegram channels.\n\n"
            "Available commands:\n"
            "/upload - Instructions for uploading videos\n"
            "/list - View your uploaded videos\n"
            "/stats - View your statistics\n"
            "/help - Show this help message\n\n"
            "Simply send a video file to upload it! 🍀"
        )
        
        await update.message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_message = (
            "🍀 Video Sharing Bot Help\n\n"
            "<b>How to use:</b>\n"
            "1. Send a video file to upload it\n"
            "2. Use /list to see your videos\n"
            "3. Click on any video to download it\n\n"
            "<b>Commands:</b>\n"
            "/start - Welcome message\n"
            "/upload - Upload instructions\n"
            "/list - List your videos\n"
            "/stats - Your statistics\n"
            "/help - This help message\n\n"
            "<b>Supported formats:</b>\n"
            "MP4, AVI, MKV, MOV, WMV, FLV, WebM\n\n"
            "<b>Maximum file size:</b> 50MB\n\n"
            "🍀 Happy video sharing!"
        )
        
        await update.message.reply_text(help_message, parse_mode=ParseMode.HTML)
    
    async def upload_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /upload command"""
        upload_message = (
            "🍀 Upload Instructions\n\n"
            "To upload a video:\n"
            "1. Simply send a video file as an attachment\n"
            "2. The bot will automatically store it\n"
            "3. You'll receive a confirmation with video ID\n\n"
            "<b>Requirements:</b>\n"
            "• File size: Maximum 50MB\n"
            "• Format: MP4, AVI, MKV, MOV, WMV, FLV, WebM\n"
            "• Send as video (not document)\n\n"
            "🍀 Ready to upload your video!"
        )
        
        await update.message.reply_text(upload_message, parse_mode=ParseMode.HTML)
    
    async def list_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /list command"""
        user_id = update.effective_user.id
        videos = self.video_manager.get_user_videos(user_id)
        
        if not videos:
            await update.message.reply_text("🍀 You haven't uploaded any videos yet!\n\nSend a video file to get started.")
            return
        
        # Create inline keyboard for video selection
        keyboard = []
        for i, video in enumerate(videos):
            file_name = video.get("file_name", f"Video {i+1}")
            video_id = video.get("video_id")
            upload_date = video.get("upload_date", "").split("T")[0]  # Just the date part
            views = video.get("views", 0)
            
            button_text = f"🍀 {file_name[:30]}{'...' if len(file_name) > 30 else ''}"
            keyboard.append([InlineKeyboardButton(button_text, callback_data=f"get_{video_id}")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = (
            f"🍀 Your Videos ({len(videos)} total)\n\n"
            "Click on any video below to download it:"
        )
        
        await update.message.reply_text(message, reply_markup=reply_markup)
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stats command"""
        user_id = update.effective_user.id
        user_videos = self.video_manager.get_user_videos(user_id)
        total_views = sum(video.get("views", 0) for video in user_videos)
        total_size = sum(video.get("file_size", 0) for video in user_videos)
        
        # Convert bytes to MB
        total_size_mb = total_size / (1024 * 1024)
        
        stats_message = (
            f"🍀 Your Statistics\n\n"
            f"<b>Videos uploaded:</b> {len(user_videos)}\n"
            f"<b>Total views:</b> {total_views}\n"
            f"<b>Total storage:</b> {total_size_mb:.2f} MB\n\n"
            f"🍀 Keep sharing!"
        )
        
        await update.message.reply_text(stats_message, parse_mode=ParseMode.HTML)
    
    async def handle_video(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle video uploads"""
        try:
            video = update.message.video
            user = update.effective_user
            
            # Check file size
            if video.file_size > config.MAX_FILE_SIZE:
                await update.message.reply_text(
                    f"🍀 Video is too large! Maximum size is {config.MAX_FILE_SIZE / (1024 * 1024):.0f}MB."
                )
                return
            
            # Send processing message
            processing_msg = await update.message.reply_text("🍀 Processing your video...")
            
            # Forward video to channel
            forwarded_message = await context.bot.forward_message(
                chat_id=config.CHANNEL_ID,
                from_chat_id=update.effective_chat.id,
                message_id=update.message.message_id
            )
            
            # Add to metadata
            video_id = self.video_manager.add_video(
                user_id=user.id,
                username=user.username or user.first_name,
                file_id=video.file_id,
                file_name=video.file_name or f"video_{video.file_id[:8]}",
                file_size=video.file_size,
                channel_message_id=forwarded_message.message_id
            )
            
            # Delete processing message
            await processing_msg.delete()
            
            # Send success message
            success_message = (
                f"🍀 Video uploaded successfully!\n\n"
                f"<b>Video ID:</b> <code>{video_id}</code>\n"
                f"<b>File name:</b> {video.file_name or 'Unknown'}\n"
                f"<b>Size:</b> {video.file_size / (1024 * 1024):.2f} MB\n\n"
                f"Use /list to see all your videos! 🍀"
            )
            
            await update.message.reply_text(success_message, parse_mode=ParseMode.HTML)
            
        except Exception as e:
            logger.error(f"Error handling video upload: {e}")
            await update.message.reply_text(
                "🍀 Sorry, there was an error uploading your video. Please try again."
            )
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries from inline keyboards"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data.startswith("get_"):
            video_id = data.replace("get_", "")
            await self.send_video(query, video_id)
    
    async def send_video(self, query, video_id: str):
        """Send a video to the user"""
        try:
            video = self.video_manager.get_video_by_id(video_id)
            
            if not video:
                await query.edit_message_text("🍀 Video not found!")
                return
            
            # Increment view count
            self.video_manager.increment_view_count(video_id)
            
            # Send the video using the stored file_id
            await query.message.reply_video(
                video=video["file_id"],
                caption=f"🍀 {video['file_name']}\n\nViews: {video.get('views', 0) + 1}"
            )
            
            await query.edit_message_text(
                f"🍀 Sending video: {video['file_name']}\n\nUse /list to see more videos!"
            )
            
        except Exception as e:
            logger.error(f"Error sending video {video_id}: {e}")
            await query.edit_message_text("🍀 Error retrieving video. Please try again.")
    
    async def run(self):
        """Start the bot"""
        logger.info("Starting Video Sharing Bot...")
        
        # Start the bot
        await self.application.initialize()
        await self.application.start()
        
        # Start polling
        await self.application.updater.start_polling(drop_pending_updates=True)
        
        logger.info("Bot is running! Press Ctrl+C to stop.")
        
        # Keep the bot running
        await self.application.updater.idle()
        
        # Cleanup
        await self.application.stop()
        await self.application.shutdown()

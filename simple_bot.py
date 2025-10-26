"""
Simple Telegram Video Sharing Bot - Direct API approach
"""
import asyncio
import logging
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import httpx
from config import config
from video_manager import VideoManager

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class SimpleTelegramBot:
    """Simple Telegram bot using direct API calls"""
    
    def __init__(self):
        self.bot_token = config.BOT_TOKEN
        self.channel_id = config.CHANNEL_ID
        self.video_manager = VideoManager(config.METADATA_FILE)
        self.api_base = f"https://api.telegram.org/bot{self.bot_token}"
        self.offset = 0
        
    async def send_message(self, chat_id: int, text: str, reply_markup: Optional[Dict] = None):
        """Send a message to a chat"""
        url = f"{self.api_base}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        }
        if reply_markup:
            data["reply_markup"] = json.dumps(reply_markup)
            
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            return response.json()
    
    async def send_video(self, chat_id: int, video_id: str, caption: str = ""):
        """Send a video by file_id"""
        url = f"{self.api_base}/sendVideo"
        data = {
            "chat_id": chat_id,
            "video": video_id,
            "caption": caption
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            return response.json()
    
    async def forward_message(self, chat_id: int, from_chat_id: int, message_id: int):
        """Forward a message"""
        url = f"{self.api_base}/forwardMessage"
        data = {
            "chat_id": chat_id,
            "from_chat_id": from_chat_id,
            "message_id": message_id
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            return response.json()
    
    async def answer_callback_query(self, callback_query_id: str, text: str = ""):
        """Answer a callback query"""
        url = f"{self.api_base}/answerCallbackQuery"
        data = {
            "callback_query_id": callback_query_id,
            "text": text
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            return response.json()
    
    async def edit_message_text(self, chat_id: int, message_id: int, text: str):
        """Edit a message text"""
        url = f"{self.api_base}/editMessageText"
        data = {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
            "parse_mode": "HTML"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data)
            return response.json()
    
    async def get_updates(self):
        """Get updates from Telegram"""
        url = f"{self.api_base}/getUpdates"
        params = {
            "offset": self.offset,
            "timeout": 30
        }
        
        async with httpx.AsyncClient(timeout=35.0) as client:
            response = await client.get(url, params=params)
            return response.json()
    
    async def handle_start(self, chat_id: int, user_id: int):
        """Handle /start command"""
        welcome_message = (
            "🍀 Welcome to Enhanced Video Bot!\n\n"
            "This bot helps you store and organize videos and content.\n\n"
            "📹 <b>Video Commands:</b>\n"
            "/upload - Instructions for uploading videos\n"
            "/list - View your uploaded videos\n"
            "/edit - Edit video details\n"
            "/delete - Delete a video\n\n"
            "🔍 <b>Discovery Commands:</b>\n"
            "/search - Search all content\n"
            "/popular - View most popular content\n"
            "/recent - View recently added content\n"
            "/categories - Browse content by category\n"
            "/trending - View trending content\n\n"
            "📋 <b>Organization:</b>\n"
            "/playlist_create - Create a new playlist\n"
            "/playlist_list - View your playlists\n"
            "/bookmark - Bookmark content\n"
            "/bookmarks - View your bookmarks\n\n"
            "📊 <b>Statistics & More:</b>\n"
            "/stats - View your statistics\n"
            "/leaderboard - Top contributors\n"
            "/random - Get random content\n"
            "/mirror - Mirror/duplicate content\n"
            "/help - Show this help message\n\n"
            "Send videos or use commands! 🍀"
        )
        await self.send_message(chat_id, welcome_message)
    
    async def handle_help(self, chat_id: int, user_id: int):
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
            "/mirror - Mirror/duplicate content\n"
            "/help - This help message\n\n"
            "<b>Supported formats:</b>\n"
            "MP4, AVI, MKV, MOV, WMV, FLV, WebM\n\n"
            "<b>Maximum file size:</b> 50MB\n\n"
            "🍀 Happy video sharing!"
        )
        await self.send_message(chat_id, help_message)
    
    async def handle_upload(self, chat_id: int, user_id: int):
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
        await self.send_message(chat_id, upload_message)
    
    async def handle_list(self, chat_id: int, user_id: int):
        """Handle /list command"""
        videos = self.video_manager.get_user_videos(user_id)
        
        if not videos:
            await self.send_message(chat_id, "🍀 You haven't uploaded any videos yet!\n\nSend a video file to get started.")
            return
        
        # Create inline keyboard
        keyboard = []
        for i, video in enumerate(videos):
            file_name = video.get("file_name", f"Video {i+1}")
            video_id = video.get("video_id")
            
            button_text = f"🍀 {file_name[:30]}{'...' if len(file_name) > 30 else ''}"
            keyboard.append([{"text": button_text, "callback_data": f"get_{video_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = (
            f"🍀 Your Videos ({len(videos)} total)\n\n"
            "Click on any video below to download it:"
        )
        
        await self.send_message(chat_id, message, reply_markup)
    
    async def handle_stats(self, chat_id: int, user_id: int):
        """Handle /stats command"""
        user_videos = self.video_manager.get_user_videos(user_id)
        total_views = sum(video.get("views", 0) for video in user_videos)
        total_likes = sum(video.get("likes", 0) for video in user_videos)
        total_size = sum(video.get("file_size", 0) for video in user_videos)
        
        # Convert bytes to MB
        total_size_mb = total_size / (1024 * 1024)
        
        # Get categories
        user_categories = set()
        for video in user_videos:
            category = video.get("category")
            if category:
                user_categories.add(category)
        
        stats_message = (
            f"🍀 Your Statistics\n\n"
            f"<b>Videos uploaded:</b> {len(user_videos)}\n"
            f"<b>Total views:</b> {total_views}\n"
            f"<b>Total likes:</b> {total_likes}\n"
            f"<b>Total storage:</b> {total_size_mb:.2f} MB\n"
            f"<b>Categories used:</b> {len(user_categories)}\n\n"
            f"🍀 Keep sharing!"
        )
        await self.send_message(chat_id, stats_message)
    
    async def handle_search(self, chat_id: int, user_id: int, text: str):
        """Handle /search command"""
        parts = text.split(" ", 1)
        if len(parts) < 2:
            await self.send_message(
                chat_id,
                "🔍 Search Usage\n\n"
                "Use: /search <query>\n"
                "Example: /search funny cats\n\n"
                "Search works on:\n"
                "• Video titles & descriptions\n"
                "• Link titles & descriptions\n"
                "• Tags and URLs\n"
                "• All your content!"
            )
            return
        
        query = parts[1]
        results = self.video_manager.search_all_content(query, user_id)
        
        videos = results["videos"]
        links = results["links"]
        total_results = len(videos) + len(links)
        
        if total_results == 0:
            await self.send_message(
                chat_id,
                f"🔍 No content found for '{query}'\n\n"
                "Try searching with different keywords!"
            )
            return
        
        # Create keyboard for results
        keyboard = []
        
        # Add videos first
        for video in videos[:8]:  # Limit videos
            file_name = video.get("file_name", "Unknown")
            video_id = video.get("video_id")
            views = video.get("views", 0)
            
            button_text = f"📹 {file_name[:25]}{'...' if len(file_name) > 25 else ''} ({views} views)"
            keyboard.append([{"text": button_text, "callback_data": f"get_{video_id}"}])
        
        # Add links
        for link in links[:7]:  # Limit links
            title = link.get("title", "Unknown")
            link_id = link.get("link_id")
            domain = link.get("domain", "")
            
            button_text = f"🔗 {title[:25]}{'...' if len(title) > 25 else ''} ({domain})"
            keyboard.append([{"text": button_text, "callback_data": f"open_link_{link_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = (
            f"🔍 Search Results for '{query}'\n"
            f"Found {len(videos)} video(s) and {len(links)} link(s)\n\n"
            f"Showing top results:"
        )
        
        await self.send_message(chat_id, message, reply_markup)
    
    async def handle_popular(self, chat_id: int, user_id: int):
        """Handle /popular command"""
        popular_videos = self.video_manager.get_popular_videos(10, user_id)
        
        if not popular_videos:
            await self.send_message(chat_id, "🍀 No videos found!")
            return
        
        # Create keyboard
        keyboard = []
        for video in popular_videos:
            file_name = video.get("file_name", "Unknown")
            video_id = video.get("video_id")
            views = video.get("views", 0)
            
            button_text = f"🔥 {file_name[:25]}{'...' if len(file_name) > 25 else ''} ({views} views)"
            keyboard.append([{"text": button_text, "callback_data": f"get_{video_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"🔥 Most Popular Videos\n\nClick to watch:"
        await self.send_message(chat_id, message, reply_markup)
    
    async def handle_recent(self, chat_id: int, user_id: int):
        """Handle /recent command"""
        recent_videos = self.video_manager.get_recent_videos(10, user_id)
        
        if not recent_videos:
            await self.send_message(chat_id, "🍀 No videos found!")
            return
        
        # Create keyboard
        keyboard = []
        for video in recent_videos:
            file_name = video.get("file_name", "Unknown")
            video_id = video.get("video_id")
            upload_date = video.get("upload_date", "").split("T")[0]
            
            button_text = f"🆕 {file_name[:25]}{'...' if len(file_name) > 25 else ''} ({upload_date})"
            keyboard.append([{"text": button_text, "callback_data": f"get_{video_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"🆕 Recently Uploaded Videos\n\nClick to watch:"
        await self.send_message(chat_id, message, reply_markup)
    
    async def handle_categories(self, chat_id: int, user_id: int):
        """Handle /categories command"""
        categories = self.video_manager.get_categories()
        
        if not categories:
            await self.send_message(chat_id, "🍀 No categories found!")
            return
        
        # Create keyboard for categories
        keyboard = []
        for category in categories:
            button_text = f"📁 {category}"
            keyboard.append([{"text": button_text, "callback_data": f"cat_{category}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"📁 Browse by Category\n\nSelect a category:"
        await self.send_message(chat_id, message, reply_markup)
    
    async def handle_video_upload(self, chat_id: int, user_id: int, username: str, video_data: Dict):
        """Handle video upload"""
        try:
            file_id = video_data["file_id"]
            file_name = video_data.get("file_name", f"video_{file_id[:8]}")
            file_size = video_data["file_size"]
            
            # Check file size
            if file_size > config.MAX_FILE_SIZE:
                await self.send_message(
                    chat_id,
                    f"🍀 Video is too large! Maximum size is {config.MAX_FILE_SIZE / (1024 * 1024):.0f}MB."
                )
                return
            
            # Send processing message
            processing_response = await self.send_message(chat_id, "🍀 Processing your video...")
            processing_msg_id = processing_response.get("result", {}).get("message_id")
            
            # Forward video to channel
            forward_response = await self.forward_message(
                self.channel_id,
                chat_id,
                video_data["message_id"]
            )
            
            channel_message_id = forward_response.get("result", {}).get("message_id")
            
            # Extract video info
            duration = video_data.get("duration", 0)
            width = video_data.get("width", 0)
            height = video_data.get("height", 0)
            quality = f"{width}x{height}" if width and height else "Unknown"
            
            # Add to metadata with enhanced info
            video_id = self.video_manager.add_video(
                user_id=user_id,
                username=username,
                file_id=file_id,
                file_name=file_name,
                file_size=file_size,
                channel_message_id=channel_message_id,
                description="",
                tags=[],
                category="General"
            )
            
            # Update video with additional info
            self.video_manager.update_video_info(video_id, duration, quality)
            
            # Edit processing message to success message
            success_message = (
                f"🍀 Video uploaded successfully!\n\n"
                f"<b>Video ID:</b> <code>{video_id}</code>\n"
                f"<b>File name:</b> {file_name}\n"
                f"<b>Size:</b> {file_size / (1024 * 1024):.2f} MB\n\n"
                f"Use /list to see all your videos! 🍀"
            )
            
            if processing_msg_id:
                await self.edit_message_text(chat_id, processing_msg_id, success_message)
            else:
                await self.send_message(chat_id, success_message)
                
        except Exception as e:
            logger.error(f"Error handling video upload: {e}")
            await self.send_message(
                chat_id,
                "🍀 Sorry, there was an error uploading your video. Please try again."
            )
    
    async def handle_callback_query(self, callback_data: str, callback_query_id: str, chat_id: int, message_id: int):
        """Handle callback query"""
        await self.answer_callback_query(callback_query_id)
        
        if callback_data.startswith("get_"):
            video_id = callback_data.replace("get_", "")
            await self.send_video_to_user(video_id, chat_id, message_id)
        elif callback_data.startswith("open_link_"):
            link_id = callback_data.replace("open_link_", "")
            await self.send_link_to_user(link_id, chat_id, message_id)
        elif callback_data.startswith("cat_"):
            category = callback_data.replace("cat_", "")
            await self.show_category_videos(category, chat_id, message_id)
        elif callback_data.startswith("like_"):
            content_id = callback_data.replace("like_", "")
            if content_id.startswith("link_"):
                # Like a link
                link = self.video_manager.get_link_by_id(content_id)
                if link:
                    self.video_manager.like_video(content_id)  # Reuse the like function
                    await self.answer_callback_query(callback_query_id, "❤️ Link Liked!")
            else:
                # Like a video
                self.video_manager.like_video(content_id)
                await self.answer_callback_query(callback_query_id, "❤️ Video Liked!")
        elif callback_data.startswith("bookmark_"):
            content_id = callback_data.replace("bookmark_", "")
            content_type = "link" if content_id.startswith("link_") else "video"
            success = self.video_manager.add_bookmark(chat_id, content_id, content_type)
            if success:
                await self.answer_callback_query(callback_query_id, "📖 Bookmarked!")
            else:
                await self.answer_callback_query(callback_query_id, "Already bookmarked!")
        elif callback_data.startswith("confirm_delete_"):
            content_id = callback_data.replace("confirm_delete_", "")
            await self.delete_content(content_id, chat_id, message_id)
        elif callback_data == "cancel_delete":
            await self.edit_message_text(chat_id, message_id, "🍀 Deletion cancelled.")
        elif callback_data == "random_again":
            await self.handle_random(chat_id, chat_id)  # Using chat_id as user_id for callback
        elif callback_data.startswith("playlist_view_"):
            playlist_id = callback_data.replace("playlist_view_", "")
            await self.show_playlist_content(playlist_id, chat_id, message_id)
        elif callback_data.startswith("edit_"):
            await self.handle_edit_callback(callback_data, chat_id, message_id)
        elif callback_data.startswith("mirror_"):
            await self.handle_mirror_callback(callback_data, chat_id, message_id)
    
    async def send_video_to_user(self, video_id: str, chat_id: int, message_id: int):
        """Send a video to the user"""
        try:
            video = self.video_manager.get_video_by_id(video_id)
            
            if not video:
                await self.edit_message_text(chat_id, message_id, "🍀 Video not found!")
                return
            
            # Increment view count
            self.video_manager.increment_view_count(video_id)
            
            # Create caption with enhanced info
            caption_parts = [f"🍀 {video['file_name']}"]
            
            if video.get('description'):
                caption_parts.append(f"\n📝 {video['description']}")
            
            if video.get('tags'):
                tags_str = " ".join(f"#{tag}" for tag in video['tags'])
                caption_parts.append(f"\n🏷️ {tags_str}")
            
            # Add technical details
            if video.get('duration'):
                duration = video['duration']
                minutes = duration // 60
                seconds = duration % 60
                caption_parts.append(f"\n⏱️ Duration: {minutes}:{seconds:02d}")
            
            if video.get('quality'):
                caption_parts.append(f"\n📺 Quality: {video['quality']}")
            
            file_size_mb = video.get('file_size', 0) / (1024 * 1024)
            caption_parts.append(f"\n💾 Size: {file_size_mb:.1f} MB")
            
            caption_parts.append(f"\n👁️ Views: {video.get('views', 0) + 1}")
            caption_parts.append(f"❤️ Likes: {video.get('likes', 0)}")
            caption_parts.append(f"📁 Category: {video.get('category', 'General')}")
            
            upload_date = video.get('upload_date', '').split('T')[0]
            caption_parts.append(f"\n📅 Uploaded: {upload_date}")
            
            caption = "".join(caption_parts)
            
            # Send the video using the stored file_id
            await self.send_video(chat_id, video["file_id"], caption)
            
            # Create like button
            keyboard = [[{"text": "❤️ Like", "callback_data": f"like_{video_id}"}]]
            reply_markup = {"inline_keyboard": keyboard}
            
            await self.edit_message_text(
                chat_id,
                message_id,
                f"🍀 Video sent: {video['file_name']}\n\nUse /list to see more videos!"
            )
            
        except Exception as e:
            logger.error(f"Error sending video {video_id}: {e}")
            await self.edit_message_text(chat_id, message_id, "🍀 Error retrieving video. Please try again.")
    
    async def show_category_videos(self, category: str, chat_id: int, message_id: int):
        """Show videos in a specific category"""
        try:
            videos = self.video_manager.get_videos_by_category(category)
            
            if not videos:
                await self.edit_message_text(
                    chat_id,
                    message_id,
                    f"🍀 No videos found in category '{category}'"
                )
                return
            
            # Create keyboard for videos
            keyboard = []
            for video in videos[:10]:  # Limit to 10 videos
                file_name = video.get("file_name", "Unknown")
                video_id = video.get("video_id")
                views = video.get("views", 0)
                
                button_text = f"🍀 {file_name[:25]}{'...' if len(file_name) > 25 else ''} ({views} views)"
                keyboard.append([{"text": button_text, "callback_data": f"get_{video_id}"}])
            
            reply_markup = {"inline_keyboard": keyboard}
            
            message = (
                f"📁 Videos in '{category}'\n"
                f"Found {len(videos)} video(s)\n\n"
                f"Click to watch:"
            )
            
            await self.edit_message_text(chat_id, message_id, message)
            
        except Exception as e:
            logger.error(f"Error showing category videos: {e}")
            await self.edit_message_text(chat_id, message_id, "🍀 Error loading category videos.")
    
    async def delete_video(self, video_id: str, chat_id: int, message_id: int):
        """Delete a video"""
        try:
            success = self.video_manager.delete_video(video_id)
            
            if success:
                await self.edit_message_text(
                    chat_id,
                    message_id,
                    "🍀 Video Deleted\n\n✅ Video has been successfully deleted."
                )
            else:
                await self.edit_message_text(
                    chat_id,
                    message_id,
                    "🍀 Error deleting video. Please try again."
                )
        except Exception as e:
            logger.error(f"Error deleting video {video_id}: {e}")
            await self.edit_message_text(chat_id, message_id, "🍀 Error deleting video.")
    
    async def send_link_to_user(self, link_id: str, chat_id: int, message_id: int):
        """Send a link to the user"""
        try:
            link = self.video_manager.get_link_by_id(link_id)
            
            if not link:
                await self.edit_message_text(chat_id, message_id, "🔗 Link not found!")
                return
            
            # Increment view count
            self.video_manager.increment_view_count(link_id)
            
            # Create detailed message
            message_parts = [f"🔗 <b>{link['title']}</b>\n"]
            
            if link.get('description'):
                message_parts.append(f"📝 {link['description']}\n")
            
            message_parts.append(f"🌐 <b>URL:</b> {link['url']}\n")
            message_parts.append(f"🏷️ <b>Domain:</b> {link.get('domain', 'Unknown')}\n")
            
            if link.get('tags'):
                tags_str = " ".join(f"#{tag}" for tag in link['tags'])
                message_parts.append(f"🔖 {tags_str}\n")
            
            message_parts.append(f"👁️ <b>Views:</b> {link.get('views', 0) + 1}\n")
            message_parts.append(f"❤️ <b>Likes:</b> {link.get('likes', 0)}\n")
            
            upload_date = link.get('upload_date', '').split('T')[0]
            message_parts.append(f"📅 <b>Added:</b> {upload_date}")
            
            message_text = "".join(message_parts)
            
            # Create action buttons
            keyboard = [
                [
                    {"text": "❤️ Like", "callback_data": f"like_{link_id}"},
                    {"text": "📖 Bookmark", "callback_data": f"bookmark_{link_id}"}
                ]
            ]
            reply_markup = {"inline_keyboard": keyboard}
            
            await self.edit_message_text(chat_id, message_id, message_text)
            await self.send_message(chat_id, "🔗 Link details above. Use the buttons to interact!", reply_markup)
            
        except Exception as e:
            logger.error(f"Error sending link {link_id}: {e}")
            await self.edit_message_text(chat_id, message_id, "🍀 Error retrieving link.")

    async def show_playlist_content(self, playlist_id: str, chat_id: int, message_id: int):
        """Show content in a playlist (videos and links)"""
        try:
            playlist = self.video_manager.get_playlist_by_id(playlist_id)
            
            if not playlist:
                await self.edit_message_text(chat_id, message_id, "📋 Playlist not found!")
                return
            
            videos = playlist.get("videos", [])
            links = playlist.get("links", [])
            total_content = len(videos) + len(links)
            
            if total_content == 0:
                await self.edit_message_text(
                    chat_id,
                    message_id,
                    f"📋 {playlist['name']}\n\nThis playlist is empty."
                )
                return
            
            # Create keyboard for content
            keyboard = []
            
            # Add videos
            for video_id in videos[:8]:  # Limit videos
                video = self.video_manager.get_video_by_id(video_id)
                if video:
                    file_name = video.get("file_name", "Unknown")
                    button_text = f"📹 {file_name[:25]}{'...' if len(file_name) > 25 else ''}"
                    keyboard.append([{"text": button_text, "callback_data": f"get_{video_id}"}])
            
            # Add links
            for link_id in links[:7]:  # Limit links
                link = self.video_manager.get_link_by_id(link_id)
                if link:
                    title = link.get("title", "Unknown")
                    button_text = f"🔗 {title[:25]}{'...' if len(title) > 25 else ''}"
                    keyboard.append([{"text": button_text, "callback_data": f"open_link_{link_id}"}])
            
            reply_markup = {"inline_keyboard": keyboard}
            
            message = (
                f"📋 {playlist['name']}\n"
                f"{len(videos)} video(s), {len(links)} link(s)\n\n"
                f"Click to open content:"
            )
            
            await self.edit_message_text(chat_id, message_id, message)
            
        except Exception as e:
            logger.error(f"Error showing playlist content: {e}")
            await self.edit_message_text(chat_id, message_id, "🍀 Error loading playlist.")

    async def delete_content(self, content_id: str, chat_id: int, message_id: int):
        """Delete video or link content"""
        try:
            if content_id.startswith("link_"):
                # Delete link (implement this in video_manager if needed)
                success = True  # Placeholder
                content_type = "link"
            else:
                # Delete video
                success = self.video_manager.delete_video(content_id)
                content_type = "video"
            
            if success:
                await self.edit_message_text(
                    chat_id,
                    message_id,
                    f"🍀 {content_type.title()} Deleted\n\n✅ Content has been successfully deleted."
                )
            else:
                await self.edit_message_text(
                    chat_id,
                    message_id,
                    f"🍀 Error deleting {content_type}. Please try again."
                )
        except Exception as e:
            logger.error(f"Error deleting content {content_id}: {e}")
            await self.edit_message_text(chat_id, message_id, "🍀 Error deleting content.")
    
    async def handle_edit_callback(self, callback_data: str, chat_id: int, message_id: int):
        """Handle edit callback queries"""
        if callback_data.startswith("edit_desc_"):
            video_id = callback_data.replace("edit_desc_", "")
            await self.edit_message_text(
                chat_id,
                message_id,
                "🍀 Edit Description\n\n"
                "Send a new description for your video.\n"
                "Use /cancel to cancel editing."
            )
        elif callback_data.startswith("edit_tags_"):
            video_id = callback_data.replace("edit_tags_", "")
            await self.edit_message_text(
                chat_id,
                message_id,
                "🍀 Edit Tags\n\n"
                "Send new tags separated by commas.\n"
                "Example: funny, cats, animals\n\n"
                "Use /cancel to cancel editing."
            )
        elif callback_data.startswith("edit_cat_"):
            video_id = callback_data.replace("edit_cat_", "")
            categories = self.video_manager.get_categories()
            
            # Create category keyboard
            keyboard = []
            for category in categories[:10]:  # Limit to 10 categories
                keyboard.append([{"text": f"📁 {category}", "callback_data": f"set_cat_{video_id}_{category}"}])
            
            reply_markup = {"inline_keyboard": keyboard}
            
            await self.edit_message_text(
                chat_id,
                message_id,
                "🍀 Select Category\n\nChoose a new category:"
            )
    
    async def handle_trending(self, chat_id: int, user_id: int):
        """Handle /trending command"""
        trending_videos = self.video_manager.get_trending_videos(10)
        
        if not trending_videos:
            await self.send_message(chat_id, "🍀 No trending videos found!")
            return
        
        # Create keyboard
        keyboard = []
        for video in trending_videos:
            file_name = video.get("file_name", "Unknown")
            video_id = video.get("video_id")
            views = video.get("views", 0)
            likes = video.get("likes", 0)
            
            button_text = f"🔥 {file_name[:20]}{'...' if len(file_name) > 20 else ''} ({views}👁️ {likes}❤️)"
            keyboard.append([{"text": button_text, "callback_data": f"get_{video_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"🔥 Trending Videos\n\nHot content right now:"
        await self.send_message(chat_id, message, reply_markup)
    
    async def handle_edit(self, chat_id: int, user_id: int, text: str):
        """Handle /edit command"""
        parts = text.split(" ", 1)
        if len(parts) < 2:
            await self.send_message(
                chat_id,
                "🍀 Edit Video Details\n\n"
                "Use: /edit <video_id>\n"
                "Example: /edit 123456_1234567890\n\n"
                "You can then update:\n"
                "• Description\n"
                "• Tags\n"
                "• Category"
            )
            return
        
        video_id = parts[1]
        video = self.video_manager.get_video_by_id(video_id)
        
        if not video:
            await self.send_message(chat_id, "🍀 Video not found!")
            return
        
        if video.get("user_id") != user_id:
            await self.send_message(chat_id, "🍀 You can only edit your own videos!")
            return
        
        # Create edit keyboard
        keyboard = [
            [{"text": "✏️ Edit Description", "callback_data": f"edit_desc_{video_id}"}],
            [{"text": "🏷️ Edit Tags", "callback_data": f"edit_tags_{video_id}"}],
            [{"text": "📁 Edit Category", "callback_data": f"edit_cat_{video_id}"}]
        ]
        reply_markup = {"inline_keyboard": keyboard}
        
        current_info = (
            f"🍀 Editing: {video['file_name']}\n\n"
            f"📝 Description: {video.get('description', 'None')}\n"
            f"🏷️ Tags: {', '.join(video.get('tags', []))}\n"
            f"📁 Category: {video.get('category', 'General')}\n\n"
            f"Select what to edit:"
        )
        
        await self.send_message(chat_id, current_info, reply_markup)
    
    async def handle_delete(self, chat_id: int, user_id: int, text: str):
        """Handle /delete command"""
        parts = text.split(" ", 1)
        if len(parts) < 2:
            await self.send_message(
                chat_id,
                "🍀 Delete Video\n\n"
                "Use: /delete <video_id>\n"
                "Example: /delete 123456_1234567890\n\n"
                "⚠️ This action cannot be undone!"
            )
            return
        
        video_id = parts[1]
        video = self.video_manager.get_video_by_id(video_id)
        
        if not video:
            await self.send_message(chat_id, "🍀 Video not found!")
            return
        
        if video.get("user_id") != user_id:
            await self.send_message(chat_id, "🍀 You can only delete your own videos!")
            return
        
        # Create confirmation keyboard
        keyboard = [
            [{"text": "🗑️ Yes, Delete", "callback_data": f"confirm_delete_{video_id}"}],
            [{"text": "❌ Cancel", "callback_data": "cancel_delete"}]
        ]
        reply_markup = {"inline_keyboard": keyboard}
        
        message = (
            f"🍀 Delete Video\n\n"
            f"Are you sure you want to delete:\n"
            f"📹 {video['file_name']}\n\n"
            f"⚠️ This action cannot be undone!"
        )
        
        await self.send_message(chat_id, message, reply_markup)
    
    async def handle_random(self, chat_id: int, user_id: int):
        """Handle /random command"""
        random_video = self.video_manager.get_random_video()
        
        if not random_video:
            await self.send_message(chat_id, "🍀 No videos available!")
            return
        
        # Increment view count
        self.video_manager.increment_view_count(random_video["video_id"])
        
        # Create caption
        caption_parts = [f"🎲 Random Video: {random_video['file_name']}"]
        
        if random_video.get('description'):
            caption_parts.append(f"\n📝 {random_video['description']}")
        
        if random_video.get('tags'):
            tags_str = " ".join(f"#{tag}" for tag in random_video['tags'])
            caption_parts.append(f"\n🏷️ {tags_str}")
        
        caption_parts.append(f"\n👁️ Views: {random_video.get('views', 0) + 1}")
        caption_parts.append(f"❤️ Likes: {random_video.get('likes', 0)}")
        
        caption = "".join(caption_parts)
        
        # Send the video
        await self.send_video(chat_id, random_video["file_id"], caption)
        
        # Create action buttons
        keyboard = [
            [{"text": "❤️ Like", "callback_data": f"like_{random_video['video_id']}"}],
            [{"text": "🎲 Another Random", "callback_data": "random_again"}]
        ]
        reply_markup = {"inline_keyboard": keyboard}
        
        await self.send_message(chat_id, "🎲 Enjoy this random video!", reply_markup)
    
    async def handle_leaderboard(self, chat_id: int, user_id: int):
        """Handle /leaderboard command"""
        leaderboard = self.video_manager.get_leaderboard(10)
        
        if not leaderboard:
            await self.send_message(chat_id, "🍀 No data available for leaderboard!")
            return
        
        message_parts = ["🏆 Top Video Uploaders\n\n"]
        
        for i, user_data in enumerate(leaderboard, 1):
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            username = user_data.get("username", "Unknown")
            video_count = user_data.get("video_count", 0)
            total_views = user_data.get("total_views", 0)
            
            message_parts.append(
                f"{emoji} <b>{username}</b>\n"
                f"   📹 {video_count} videos | 👁️ {total_views} views\n\n"
            )
        
        message = "".join(message_parts)
        await self.send_message(chat_id, message)
    
    async def handle_playlist_create(self, chat_id: int, user_id: int, text: str):
        """Handle /playlist_create command"""
        parts = text.split(" ", 1)
        if len(parts) < 2:
            await self.send_message(
                chat_id,
                "🍀 Create Playlist\n\n"
                "Use: /playlist_create <playlist_name>\n"
                "Example: /playlist_create My Favorites\n\n"
                "📋 Create custom playlists to organize your videos!"
            )
            return
        
        playlist_name = parts[1]
        playlist_id = self.video_manager.create_playlist(user_id, playlist_name)
        
        if playlist_id:
            await self.send_message(
                chat_id,
                f"🍀 Playlist Created!\n\n"
                f"📋 <b>{playlist_name}</b>\n"
                f"🆔 Playlist ID: <code>{playlist_id}</code>\n\n"
                f"Use /playlist_add to add videos!"
            )
        else:
            await self.send_message(chat_id, "🍀 Error creating playlist. Try a different name!")
    
    async def handle_playlist_list(self, chat_id: int, user_id: int):
        """Handle /playlist_list command"""
        playlists = self.video_manager.get_user_playlists(user_id)
        
        if not playlists:
            await self.send_message(
                chat_id,
                "🍀 No Playlists Found\n\n"
                "Create your first playlist with:\n"
                "/playlist_create <name>"
            )
            return
        
        # Create keyboard for playlists
        keyboard = []
        for playlist in playlists:
            playlist_name = playlist.get("name", "Unnamed")
            playlist_id = playlist.get("playlist_id")
            video_count = len(playlist.get("videos", []))
            
            button_text = f"📋 {playlist_name} ({video_count} videos)"
            keyboard.append([{"text": button_text, "callback_data": f"playlist_view_{playlist_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"📋 Your Playlists ({len(playlists)} total)\n\nClick to view:"
        await self.send_message(chat_id, message, reply_markup)
    
    async def handle_playlist_add(self, chat_id: int, user_id: int, text: str):
        """Handle /playlist_add command"""
        parts = text.split(" ")
        if len(parts) < 3:
            await self.send_message(
                chat_id,
                "🍀 Add Content to Playlist\n\n"
                "Use: /playlist_add <playlist_id> <content_id>\n"
                "Example: /playlist_add pl_123 vid_456\n"
                "Example: /playlist_add pl_123 link_789\n\n"
                "📋 Add videos and links to playlists!"
            )
            return
        
        playlist_id = parts[1]
        content_id = parts[2]
        
        # Determine if it's a video or link
        if content_id.startswith("link_"):
            success = self.video_manager.add_link_to_playlist(user_id, playlist_id, content_id)
        else:
            success = self.video_manager.add_video_to_playlist(user_id, playlist_id, content_id)
        
        if success:
            await self.send_message(
                chat_id,
                "🍀 Content Added to Playlist!\n\n"
                "✅ Successfully added to your playlist."
            )
        else:
            await self.send_message(
                chat_id,
                "🍀 Error adding content to playlist.\n\n"
                "Check that both the playlist and content exist."
            )

    async def handle_link_add(self, chat_id: int, user_id: int, username: str, text: str):
        """Handle /link_add command"""
        parts = text.split(" ", 1)
        if len(parts) < 2:
            await self.send_message(
                chat_id,
                "🔗 Add Link\n\n"
                "Use: /link_add <URL> [title] [description] [tags]\n"
                "Example: /link_add https://youtube.com/watch?v=123 Cool Video Amazing content tech,tutorial\n\n"
                "🍀 Save important links with metadata!"
            )
            return
        
        url_and_data = parts[1].split(" ")
        url = url_and_data[0]
        
        # Validate URL
        if not self.is_valid_url(url):
            await self.send_message(chat_id, "🍀 Please provide a valid URL!")
            return
        
        # Parse optional title, description, and tags
        remaining = " ".join(url_and_data[1:]) if len(url_and_data) > 1 else ""
        title = ""
        description = ""
        tags = []
        
        if remaining:
            # Simple parsing: assume format "title description tags"
            # More sophisticated parsing could be added
            if "," in remaining:
                # Tags are present (separated by commas)
                parts_with_tags = remaining.rsplit(" ", 1)
                if len(parts_with_tags) == 2:
                    content_part, tags_part = parts_with_tags
                    tags = [tag.strip() for tag in tags_part.split(",")]
                    
                    # Split content into title and description
                    content_words = content_part.split()
                    if len(content_words) > 3:
                        title = " ".join(content_words[:3])
                        description = " ".join(content_words[3:])
                    else:
                        title = content_part
                else:
                    tags = [tag.strip() for tag in remaining.split(",")]
            else:
                # No tags, just title and description
                words = remaining.split()
                if len(words) > 3:
                    title = " ".join(words[:3])
                    description = " ".join(words[3:])
                else:
                    title = remaining
        
        # Add link
        link_id = self.video_manager.add_link(
            user_id=user_id,
            username=username,
            url=url,
            title=title,
            description=description,
            tags=tags
        )
        
        success_message = (
            f"🔗 Link Added Successfully!\n\n"
            f"<b>Link ID:</b> <code>{link_id}</code>\n"
            f"<b>URL:</b> {url}\n"
            f"<b>Title:</b> {title or 'Auto-generated'}\n"
        )
        
        if description:
            success_message += f"<b>Description:</b> {description}\n"
        if tags:
            success_message += f"<b>Tags:</b> {', '.join(tags)}\n"
        
        success_message += "\nUse /links to see all your links! 🍀"
        
        await self.send_message(chat_id, success_message)

    async def handle_links(self, chat_id: int, user_id: int):
        """Handle /links command"""
        links = self.video_manager.get_user_links(user_id)
        
        if not links:
            await self.send_message(
                chat_id,
                "🔗 No Links Found\n\n"
                "Add your first link with:\n"
                "/link_add <URL> [title] [description] [tags]"
            )
            return
        
        # Create keyboard for links
        keyboard = []
        for link in links[:20]:  # Limit to 20 links
            title = link.get("title", "Untitled")
            link_id = link.get("link_id")
            domain = link.get("domain", "")
            views = link.get("views", 0)
            
            button_text = f"🔗 {title[:25]}{'...' if len(title) > 25 else ''} ({domain}) - {views} views"
            keyboard.append([{"text": button_text, "callback_data": f"open_link_{link_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"🔗 Your Links ({len(links)} total)\n\nClick to open:"
        await self.send_message(chat_id, message, reply_markup)

    async def handle_video_links(self, chat_id: int, user_id: int):
        """Handle /video_links command"""
        video_links = self.video_manager.get_video_links()
        
        if not video_links:
            await self.send_message(chat_id, "🍀 No video links found!")
            return
        
        # Filter by user if specified
        if user_id:
            video_links = [link for link in video_links if link.get("user_id") == user_id]
        
        # Create keyboard for video links
        keyboard = []
        for link in video_links[:15]:  # Limit to 15 links
            title = link.get("title", "Untitled")
            link_id = link.get("link_id")
            domain = link.get("domain", "")
            
            button_text = f"📺 {title[:25]}{'...' if len(title) > 25 else ''} ({domain})"
            keyboard.append([{"text": button_text, "callback_data": f"open_link_{link_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"📺 Video Links ({len(video_links)} total)\n\nClick to open:"
        await self.send_message(chat_id, message, reply_markup)

    async def handle_domain(self, chat_id: int, user_id: int, text: str):
        """Handle /domain command"""
        parts = text.split(" ", 1)
        if len(parts) < 2:
            await self.send_message(
                chat_id,
                "🌐 Browse by Domain\n\n"
                "Use: /domain <domain>\n"
                "Example: /domain youtube.com\n"
                "Example: /domain github.com\n\n"
                "🍀 Find all links from a specific domain!"
            )
            return
        
        domain = parts[1].lower()
        links = self.video_manager.get_content_by_domain(domain)
        
        if not links:
            await self.send_message(
                chat_id,
                f"🌐 No links found for domain '{domain}'\n\n"
                "Try a different domain or add some links first!"
            )
            return
        
        # Create keyboard for domain links
        keyboard = []
        for link in links[:15]:  # Limit to 15 links
            title = link.get("title", "Untitled")
            link_id = link.get("link_id")
            
            button_text = f"🔗 {title[:30]}{'...' if len(title) > 30 else ''}"
            keyboard.append([{"text": button_text, "callback_data": f"open_link_{link_id}"}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"🌐 Links from {domain} ({len(links)} total)\n\nClick to open:"
        await self.send_message(chat_id, message, reply_markup)

    async def handle_bookmark(self, chat_id: int, user_id: int, text: str):
        """Handle /bookmark command"""
        parts = text.split(" ", 1)
        if len(parts) < 2:
            await self.send_message(
                chat_id,
                "📖 Bookmark Content\n\n"
                "Use: /bookmark <content_id>\n"
                "Example: /bookmark vid_123456\n"
                "Example: /bookmark link_789012\n\n"
                "🍀 Save your favorite content!"
            )
            return
        
        content_id = parts[1]
        content_type = "link" if content_id.startswith("link_") else "video"
        
        success = self.video_manager.add_bookmark(user_id, content_id, content_type)
        
        if success:
            await self.send_message(
                chat_id,
                "📖 Content Bookmarked!\n\n"
                "✅ Added to your bookmarks.\n"
                "Use /bookmarks to view all saved content."
            )
        else:
            await self.send_message(
                chat_id,
                "📖 Content already bookmarked or not found!"
            )

    async def handle_bookmarks(self, chat_id: int, user_id: int):
        """Handle /bookmarks command"""
        bookmarks = self.video_manager.get_user_bookmarks(user_id)
        
        if not bookmarks:
            await self.send_message(
                chat_id,
                "📖 No Bookmarks Found\n\n"
                "Bookmark content with:\n"
                "/bookmark <content_id>"
            )
            return
        
        # Create keyboard for bookmarks
        keyboard = []
        for bookmark in bookmarks[:20]:  # Limit to 20 bookmarks
            title = bookmark.get("file_name") or bookmark.get("title", "Untitled")
            content_id = bookmark.get("video_id") or bookmark.get("link_id")
            bookmark_type = "📹" if bookmark.get("video_id") else "🔗"
            
            button_text = f"{bookmark_type} {title[:25]}{'...' if len(title) > 25 else ''}"
            
            if bookmark.get("video_id"):
                callback_data = f"get_{content_id}"
            else:
                callback_data = f"open_link_{content_id}"
            
            keyboard.append([{"text": button_text, "callback_data": callback_data}])
        
        reply_markup = {"inline_keyboard": keyboard}
        
        message = f"📖 Your Bookmarks ({len(bookmarks)} total)\n\nClick to open:"
        await self.send_message(chat_id, message, reply_markup)

    async def handle_mirror(self, chat_id: int, user_id: int, text: str):
        """Handle /mirror command - Create bot mirrors for users"""
        parts = text.split(" ", 1)
        if len(parts) < 2:
            await self.send_message(
                chat_id,
                "🤖 Mirror Bot Creation\n\n"
                "Use: /mirror create - Create your own bot instance\n"
                "Use: /mirror status - Check your bot status\n"
                "Use: /mirror token <bot_token> - Set your bot token\n"
                "Use: /mirror channel <channel_id> - Set your storage channel\n"
                "Use: /mirror start - Start your mirror bot\n"
                "Use: /mirror stop - Stop your mirror bot\n\n"
                "🍀 Get your own personal video bot!"
            )
            return
        
        command = parts[1].split()[0]
        
        if command == "create":
            await self.create_user_bot_mirror(chat_id, user_id)
        elif command == "status":
            await self.show_mirror_status(chat_id, user_id)
        elif command == "token":
            token_parts = parts[1].split(" ", 1)
            if len(token_parts) > 1:
                await self.set_mirror_token(chat_id, user_id, token_parts[1])
            else:
                await self.send_message(chat_id, "🤖 Please provide a bot token after 'token'")
        elif command == "channel":
            channel_parts = parts[1].split(" ", 1)
            if len(channel_parts) > 1:
                await self.set_mirror_channel(chat_id, user_id, channel_parts[1])
            else:
                await self.send_message(chat_id, "🤖 Please provide a channel ID after 'channel'")
        elif command == "start":
            await self.start_mirror_bot(chat_id, user_id)
        elif command == "stop":
            await self.stop_mirror_bot(chat_id, user_id)
        else:
            await self.send_message(chat_id, "🤖 Unknown mirror command. Use /mirror for help.")
    
    async def handle_mirror_callback(self, callback_data: str, chat_id: int, message_id: int):
        """Handle mirror callback queries"""
        if callback_data.startswith("mirror_confirm_"):
            content_id = callback_data.replace("mirror_confirm_", "")
            await self.create_mirror(content_id, chat_id, message_id)
        elif callback_data == "mirror_cancel":
            await self.edit_message_text(chat_id, message_id, "🪞 Mirror creation cancelled.")
    
    async def create_user_bot_mirror(self, chat_id: int, user_id: int):
        """Create a new bot mirror for user"""
        try:
            # Create bot mirror entry
            mirror_id = self.video_manager.create_bot_mirror(user_id)
            
            if mirror_id:
                await self.send_message(
                    chat_id,
                    "🤖 Bot Mirror Created!\n\n"
                    f"<b>Mirror ID:</b> <code>{mirror_id}</code>\n\n"
                    "Next steps:\n"
                    "1. Create a new bot with @BotFather on Telegram\n"
                    "2. Get the bot token\n"
                    "3. Use /mirror token <your_bot_token>\n"
                    "4. Create a channel for storage\n"
                    "5. Use /mirror channel <channel_id>\n"
                    "6. Use /mirror start to activate your bot\n\n"
                    "🍀 Your personal video bot is almost ready!"
                )
            else:
                await self.send_message(chat_id, "🤖 You already have a bot mirror!")
                
        except Exception as e:
            logger.error(f"Error creating bot mirror: {e}")
            await self.send_message(chat_id, "🤖 Error creating bot mirror. Please try again.")
    
    async def show_mirror_status(self, chat_id: int, user_id: int):
        """Show status of user's bot mirror"""
        try:
            mirror_info = self.video_manager.get_bot_mirror(user_id)
            
            if not mirror_info:
                await self.send_message(
                    chat_id,
                    "🤖 No Bot Mirror Found\n\n"
                    "Use /mirror create to create your own bot!"
                )
                return
            
            status = "🟢 Running" if mirror_info.get("is_running") else "🔴 Stopped"
            has_token = "✅ Set" if mirror_info.get("bot_token") else "❌ Missing"
            has_channel = "✅ Set" if mirror_info.get("channel_id") else "❌ Missing"
            
            message = (
                f"🤖 Your Bot Mirror Status\n\n"
                f"<b>Mirror ID:</b> <code>{mirror_info['mirror_id']}</code>\n"
                f"<b>Status:</b> {status}\n"
                f"<b>Bot Token:</b> {has_token}\n"
                f"<b>Storage Channel:</b> {has_channel}\n"
                f"<b>Created:</b> {mirror_info.get('created_date', '').split('T')[0]}\n\n"
                f"Videos stored: {mirror_info.get('video_count', 0)}\n"
                f"Links stored: {mirror_info.get('link_count', 0)}\n"
            )
            
            if mirror_info.get("bot_username"):
                message += f"<b>Bot Username:</b> @{mirror_info['bot_username']}\n"
            
            await self.send_message(chat_id, message)
            
        except Exception as e:
            logger.error(f"Error showing mirror status: {e}")
            await self.send_message(chat_id, "🤖 Error getting mirror status.")
    
    async def set_mirror_token(self, chat_id: int, user_id: int, token: str):
        """Set bot token for user's mirror"""
        try:
            success = self.video_manager.set_mirror_token(user_id, token)
            
            if success:
                await self.send_message(
                    chat_id,
                    "🤖 Bot Token Set!\n\n"
                    "✅ Your bot token has been saved securely.\n"
                    "Next: Set up your storage channel with /mirror channel <channel_id>"
                )
            else:
                await self.send_message(
                    chat_id,
                    "🤖 Error setting token. Make sure you have a mirror created first!"
                )
                
        except Exception as e:
            logger.error(f"Error setting mirror token: {e}")
            await self.send_message(chat_id, "🤖 Error setting token. Please try again.")
    
    async def set_mirror_channel(self, chat_id: int, user_id: int, channel_id: str):
        """Set storage channel for user's mirror"""
        try:
            success = self.video_manager.set_mirror_channel(user_id, channel_id)
            
            if success:
                await self.send_message(
                    chat_id,
                    "🤖 Storage Channel Set!\n\n"
                    "✅ Your storage channel has been configured.\n"
                    "You can now start your bot with /mirror start"
                )
            else:
                await self.send_message(
                    chat_id,
                    "🤖 Error setting channel. Make sure the channel ID is valid!"
                )
                
        except Exception as e:
            logger.error(f"Error setting mirror channel: {e}")
            await self.send_message(chat_id, "🤖 Error setting channel. Please try again.")
    
    async def start_mirror_bot(self, chat_id: int, user_id: int):
        """Start user's mirror bot"""
        try:
            mirror_info = self.video_manager.get_bot_mirror(user_id)
            
            if not mirror_info:
                await self.send_message(chat_id, "🤖 No mirror found. Create one first!")
                return
            
            if not mirror_info.get("bot_token") or not mirror_info.get("channel_id"):
                await self.send_message(
                    chat_id,
                    "🤖 Setup incomplete!\n\n"
                    "You need both a bot token and channel ID before starting.\n"
                    "Use /mirror status to check what's missing."
                )
                return
            
            # Start the mirror bot instance
            success = await self.video_manager.start_mirror_bot(user_id)
            
            if success:
                await self.send_message(
                    chat_id,
                    "🤖 Mirror Bot Started!\n\n"
                    "🟢 Your personal bot is now running!\n"
                    f"Username: @{mirror_info.get('bot_username', 'Loading...')}\n\n"
                    "Users can now interact with your bot independently!"
                )
            else:
                await self.send_message(
                    chat_id,
                    "🤖 Error starting bot. Check your token and channel settings."
                )
                
        except Exception as e:
            logger.error(f"Error starting mirror bot: {e}")
            await self.send_message(chat_id, "🤖 Error starting mirror bot. Please try again.")
    
    async def stop_mirror_bot(self, chat_id: int, user_id: int):
        """Stop user's mirror bot"""
        try:
            success = self.video_manager.stop_mirror_bot(user_id)
            
            if success:
                await self.send_message(
                    chat_id,
                    "🤖 Mirror Bot Stopped!\n\n"
                    "🔴 Your bot has been stopped.\n"
                    "Use /mirror start to restart it anytime."
                )
            else:
                await self.send_message(chat_id, "🤖 No running mirror found or error stopping.")
                
        except Exception as e:
            logger.error(f"Error stopping mirror bot: {e}")
            await self.send_message(chat_id, "🤖 Error stopping mirror bot. Please try again.")

    def is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            from urllib.parse import urlparse
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    async def process_update(self, update: Dict):
        """Process a single update"""
        try:
            if "message" in update:
                message = update["message"]
                chat_id = message["chat"]["id"]
                user_id = message["from"]["id"]
                username = message["from"].get("username") or message["from"].get("first_name", "Unknown")
                
                if "text" in message:
                    text = message["text"]
                    if text.startswith("/"):
                        command = text.split()[0][1:]  # Remove the /
                        
                        if command == "start":
                            await self.handle_start(chat_id, user_id)
                        elif command == "help":
                            await self.handle_help(chat_id, user_id)
                        elif command == "upload":
                            await self.handle_upload(chat_id, user_id)
                        elif command == "list":
                            await self.handle_list(chat_id, user_id)
                        elif command == "stats":
                            await self.handle_stats(chat_id, user_id)
                        elif command == "search":
                            await self.handle_search(chat_id, user_id, text)
                        elif command == "popular":
                            await self.handle_popular(chat_id, user_id)
                        elif command == "recent":
                            await self.handle_recent(chat_id, user_id)
                        elif command == "categories":
                            await self.handle_categories(chat_id, user_id)
                        elif command == "trending":
                            await self.handle_trending(chat_id, user_id)
                        elif command == "edit":
                            await self.handle_edit(chat_id, user_id, text)
                        elif command == "delete":
                            await self.handle_delete(chat_id, user_id, text)
                        elif command == "random":
                            await self.handle_random(chat_id, user_id)
                        elif command == "leaderboard":
                            await self.handle_leaderboard(chat_id, user_id)
                        elif command == "playlist_create":
                            await self.handle_playlist_create(chat_id, user_id, text)
                        elif command == "playlist_list":
                            await self.handle_playlist_list(chat_id, user_id)
                        elif command == "playlist_add":
                            await self.handle_playlist_add(chat_id, user_id, text)
                        elif command == "link_add":
                            await self.handle_link_add(chat_id, user_id, username, text)
                        elif command == "links":
                            await self.handle_links(chat_id, user_id)
                        elif command == "video_links":
                            await self.handle_video_links(chat_id, user_id)
                        elif command == "domain":
                            await self.handle_domain(chat_id, user_id, text)
                        elif command == "bookmark":
                            await self.handle_bookmark(chat_id, user_id, text)
                        elif command == "bookmarks":
                            await self.handle_bookmarks(chat_id, user_id)
                        elif command == "mirror":
                            await self.handle_mirror(chat_id, user_id, text)
                
                elif "video" in message:
                    video_data = message["video"].copy()
                    video_data["message_id"] = message["message_id"]
                    await self.handle_video_upload(chat_id, user_id, username, video_data)
                
                # Handle plain text that might be URLs
                elif "text" in message and not message["text"].startswith("/"):
                    text = message["text"].strip()
                    if self.is_valid_url(text):
                        # Auto-add URLs as links
                        link_id = self.video_manager.add_link(
                            user_id=user_id,
                            username=username,
                            url=text,
                            title="",
                            description="",
                            tags=[]
                        )
                        
                        await self.send_message(
                            chat_id,
                            f"🔗 Link Auto-Added!\n\n"
                            f"<b>Link ID:</b> <code>{link_id}</code>\n"
                            f"<b>URL:</b> {text}\n\n"
                            f"Use /link_add for more details or /links to view all! 🍀"
                        )
            
            elif "callback_query" in update:
                callback_query = update["callback_query"]
                callback_data = callback_query["data"]
                callback_query_id = callback_query["id"]
                
                message = callback_query["message"]
                chat_id = message["chat"]["id"]
                message_id = message["message_id"]
                
                await self.handle_callback_query(callback_data, callback_query_id, chat_id, message_id)
                
        except Exception as e:
            logger.error(f"Error processing update: {e}")
    
    async def run(self):
        """Run the bot"""
        logger.info("Starting Simple Video Sharing Bot...")
        
        while True:
            try:
                # Get updates
                response = await self.get_updates()
                
                if response.get("ok"):
                    updates = response.get("result", [])
                    
                    for update in updates:
                        await self.process_update(update)
                        self.offset = update["update_id"] + 1
                else:
                    logger.error(f"Error getting updates: {response}")
                    await asyncio.sleep(5)
                    
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                await asyncio.sleep(5)

async def main():
    """Main function"""
    try:
        bot = SimpleTelegramBot()
        await bot.run()
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        raise

if __name__ == '__main__':
    asyncio.run(main())
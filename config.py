"""
Configuration settings for the Telegram Video Bot
"""
import os
import logging

logger = logging.getLogger(__name__)

class Config:
    """Configuration class for bot settings"""
    
    def __init__(self):
        # Bot token from BotFather
        self.BOT_TOKEN = os.getenv('BOT_TOKEN')
        if not self.BOT_TOKEN:
            raise ValueError("BOT_TOKEN environment variable is required")
        
        # Channel ID for video storage (should start with -100 for supergroups/channels)
        self.CHANNEL_ID = os.getenv('CHANNEL_ID')
        if not self.CHANNEL_ID:
            raise ValueError("CHANNEL_ID environment variable is required")
        
        # Convert to integer if it's a string
        try:
            self.CHANNEL_ID = int(self.CHANNEL_ID)
        except ValueError:
            raise ValueError("CHANNEL_ID must be a valid integer")
        
        # Metadata file path
        self.METADATA_FILE = "metadata/videos.json"
        
        # Maximum file size (50MB in bytes)
        self.MAX_FILE_SIZE = 4000 * 1024 * 1024
        
        # Supported video formats
        self.SUPPORTED_FORMATS = ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm']
        
        logger.info("Configuration loaded successfully")

# Global config instance
config = Config()

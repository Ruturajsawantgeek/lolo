#!/usr/bin/env python3
"""
Main entry point for the Telegram Video Sharing Bot
"""
import logging
import asyncio
from bot import VideoBot

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def main():
    """Main function to start the bot"""
    try:
        bot = VideoBot()
        await bot.run()
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        raise

if __name__ == '__main__':
    asyncio.run(main())

# Overview

This is a Telegram Video Sharing Bot that allows users to upload and manage videos through Telegram channels. The bot acts as a video storage and retrieval system, leveraging Telegram's infrastructure for file hosting while maintaining metadata locally. Users can upload videos, view their uploaded content, and access statistics about their uploads through simple bot commands.

**Status**: ✅ Successfully deployed and running
**Last Updated**: August 17, 2025
**Implementation**: Direct Telegram API approach using httpx for HTTP requests

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Core Components

**Bot Architecture**: Built using the python-telegram-bot library with an event-driven architecture. The main bot class (`VideoBot`) handles command routing and message processing through dedicated handlers for different types of user interactions.

**Video Management**: Centralized video operations through the `VideoManager` class, which handles metadata persistence, video cataloging, and storage coordination. This separation allows for clean data management independent of the bot interface.

**Configuration Management**: Environment-based configuration system that securely manages sensitive data like bot tokens and channel IDs. The configuration validates required settings at startup to prevent runtime failures.

**Storage Strategy**: Hybrid approach using Telegram channels for actual video file storage and local JSON files for metadata. This leverages Telegram's free file hosting while maintaining fast local access to video information and user statistics.

## Data Flow

**Upload Process**: Videos are received by the bot, validated for format and size constraints, forwarded to a designated Telegram channel for storage, and then cataloged locally with metadata including user information and channel message references.

**Retrieval Process**: Users can list their videos through bot commands, which query the local metadata store and present results with inline keyboards for easy navigation and selection.

## File Organization

**Metadata Storage**: JSON-based persistence in the `metadata/` directory, providing simple file-based data storage without requiring a database setup. The metadata includes user mappings, video details, and upload timestamps.

**Modular Design**: Clear separation of concerns with dedicated modules for bot operations (`bot.py`), video management (`video_manager.py`), and configuration (`config.py`).

# External Dependencies

**Telegram Bot API**: Primary interface through the python-telegram-bot library for handling user interactions, file transfers, and channel operations.

**Telegram Channel**: Dedicated Telegram channel or supergroup used as the backend storage system for video files. Requires proper bot permissions for posting and file management.

**File System**: Local file system dependency for metadata persistence and temporary file operations during upload processing.

**Environment Variables**: Runtime configuration through BOT_TOKEN and CHANNEL_ID environment variables for secure credential management.
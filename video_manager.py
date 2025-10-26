"""
Video Manager for handling video metadata and storage operations
"""
import json
import os
import logging
from datetime import datetime
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class VideoManager:
    """Manages video metadata and storage operations"""

    def __init__(self, metadata_file: str = "metadata/videos.json"):
        self.metadata_file = metadata_file
        self.ensure_metadata_directory()

    def ensure_metadata_directory(self):
        """Ensure metadata directory exists"""
        os.makedirs(os.path.dirname(self.metadata_file), exist_ok=True)

        # Initialize metadata file if it doesn't exist
        if not os.path.exists(self.metadata_file):
            self.save_metadata({})

    def load_metadata(self) -> Dict:
        """Load video metadata from JSON file"""
        try:
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning(f"Error loading metadata: {e}. Returning empty dict.")
            return {}

    def save_metadata(self, metadata: Dict):
        """Save video metadata to JSON file"""
        try:
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving metadata: {e}")
            raise

    def add_video(self, user_id: int, username: str, file_id: str, 
                  file_name: str, file_size: int, channel_message_id: int,
                  description: str = "", tags: List[str] = None, category: str = "General") -> str:
        """Add a new video to metadata"""
        metadata = self.load_metadata()

        # Generate unique video ID
        video_id = f"{user_id}_{int(datetime.now().timestamp())}"

        # Create video entry
        video_entry = {
            "video_id": video_id,
            "user_id": user_id,
            "username": username,
            "file_id": file_id,
            "file_name": file_name,
            "file_size": file_size,
            "channel_message_id": channel_message_id,
            "upload_date": datetime.now().isoformat(),
            "views": 0,
            "description": description,
            "tags": tags or [],
            "category": category,
            "likes": 0,
            "duration": 0,
            "thumbnail_id": None
        }

        # Add to metadata
        if str(user_id) not in metadata:
            metadata[str(user_id)] = []

        metadata[str(user_id)].append(video_entry)

        # Save metadata
        self.save_metadata(metadata)

        logger.info(f"Added video {video_id} for user {user_id}")
        return video_id

    def get_user_videos(self, user_id: int) -> List[Dict]:
        """Get all videos for a specific user"""
        metadata = self.load_metadata()
        return metadata.get(str(user_id), [])

    def get_video_by_id(self, video_id: str) -> Optional[Dict]:
        """Get a specific video by ID"""
        metadata = self.load_metadata()

        for user_videos in metadata.values():
            for video in user_videos:
                if video.get("video_id") == video_id:
                    return video

        return None

    def increment_view_count(self, video_id: str):
        """Increment view count for a video"""
        metadata = self.load_metadata()

        for user_id, user_videos in metadata.items():
            for video in user_videos:
                if video.get("video_id") == video_id:
                    video["views"] = video.get("views", 0) + 1
                    self.save_metadata(metadata)
                    return

    def get_total_videos(self) -> int:
        """Get total number of videos stored"""
        metadata = self.load_metadata()
        total = 0
        for user_videos in metadata.values():
            total += len(user_videos)
        return total

    def get_user_video_count(self, user_id: int) -> int:
        """Get video count for a specific user"""
        user_videos = self.get_user_videos(user_id)
        return len(user_videos)

    def search_videos(self, query: str, user_id: int = None) -> List[Dict]:
        """Search videos by title, description, or tags"""
        metadata = self.load_metadata()
        results = []
        query_lower = query.lower()

        users_to_search = [str(user_id)] if user_id else metadata.keys()

        for uid in users_to_search:
            user_videos = metadata.get(uid, [])
            for video in user_videos:
                # Search in file name
                if query_lower in video.get("file_name", "").lower():
                    results.append(video)
                    continue

                # Search in description
                if query_lower in video.get("description", "").lower():
                    results.append(video)
                    continue

                # Search in tags
                tags = video.get("tags", [])
                if any(query_lower in tag.lower() for tag in tags):
                    results.append(video)
                    continue

        return results

    def get_videos_by_category(self, category: str, user_id: int = None) -> List[Dict]:
        """Get videos by category"""
        metadata = self.load_metadata()
        results = []

        users_to_search = [str(user_id)] if user_id else metadata.keys()

        for uid in users_to_search:
            user_videos = metadata.get(uid, [])
            for video in user_videos:
                if video.get("category", "").lower() == category.lower():
                    results.append(video)

        return results

    def get_popular_videos(self, limit: int = 10, user_id: int = None) -> List[Dict]:
        """Get most viewed videos"""
        metadata = self.load_metadata()
        all_videos = []

        users_to_search = [str(user_id)] if user_id else metadata.keys()

        for uid in users_to_search:
            user_videos = metadata.get(uid, [])
            all_videos.extend(user_videos)

        # Sort by views in descending order
        sorted_videos = sorted(all_videos, key=lambda x: x.get("views", 0), reverse=True)
        return sorted_videos[:limit]

    def get_recent_videos(self, limit: int = 10, user_id: int = None) -> List[Dict]:
        """Get most recently uploaded videos"""
        metadata = self.load_metadata()
        all_videos = []

        users_to_search = [str(user_id)] if user_id else metadata.keys()

        for uid in users_to_search:
            user_videos = metadata.get(uid, [])
            all_videos.extend(user_videos)

        # Sort by upload date in descending order
        sorted_videos = sorted(all_videos, key=lambda x: x.get("upload_date", ""), reverse=True)
        return sorted_videos[:limit]

    def update_video_details(self, video_id: str, description: str = None, 
                           tags: List[str] = None, category: str = None):
        """Update video details"""
        metadata = self.load_metadata()

        for user_id, user_videos in metadata.items():
            for video in user_videos:
                if video.get("video_id") == video_id:
                    if description is not None:
                        video["description"] = description
                    if tags is not None:
                        video["tags"] = tags
                    if category is not None:
                        video["category"] = category

                    self.save_metadata(metadata)
                    return True
        return False

    def like_video(self, video_id: str):
        """Increment like count for a video"""
        metadata = self.load_metadata()

        for user_id, user_videos in metadata.items():
            for video in user_videos:
                if video.get("video_id") == video_id:
                    video["likes"] = video.get("likes", 0) + 1
                    self.save_metadata(metadata)
                    return

    def get_categories(self) -> List[str]:
        """Get all unique categories"""
        metadata = self.load_metadata()
        categories = set()

        for user_videos in metadata.values():
            for video in user_videos:
                category = video.get("category")
                if category:
                    categories.add(category)

        return sorted(list(categories))

    def get_all_tags(self) -> List[str]:
        """Get all unique tags"""
        metadata = self.load_metadata()
        tags = set()

        for user_videos in metadata.values():
            for video in user_videos:
                video_tags = video.get("tags", [])
                tags.update(video_tags)

        return sorted(list(tags))

    def update_video_info(self, video_id: str, duration: int = None, quality: str = None):
        """Update additional video information"""
        metadata = self.load_metadata()

        for user_id, user_videos in metadata.items():
            for video in user_videos:
                if video.get("video_id") == video_id:
                    if duration is not None:
                        video["duration"] = duration
                    if quality is not None:
                        video["quality"] = quality

                    self.save_metadata(metadata)
                    return True
        return False

    def delete_video(self, video_id: str) -> bool:
        """Delete a video"""
        metadata = self.load_metadata()

        for user_id, user_videos in metadata.items():
            for i, video in enumerate(user_videos):
                if video.get("video_id") == video_id:
                    del user_videos[i]
                    self.save_metadata(metadata)
                    return True
        return False

    def get_random_video(self) -> Optional[Dict]:
        """Get a random video"""
        metadata = self.load_metadata()
        all_videos = []

        for user_videos in metadata.values():
            all_videos.extend(user_videos)

        if not all_videos:
            return None

        import random
        return random.choice(all_videos)

    def get_trending_videos(self, limit: int = 10) -> List[Dict]:
        """Get trending videos based on recent views and likes"""
        metadata = self.load_metadata()
        all_videos = []

        for user_videos in metadata.values():
            all_videos.extend(user_videos)

        # Calculate trending score (views + likes * 2) with recent bias
        from datetime import datetime, timedelta
        now = datetime.now()

        for video in all_videos:
            upload_date = datetime.fromisoformat(video.get("upload_date", now.isoformat()))
            days_old = (now - upload_date).days
            recency_multiplier = max(0.1, 1 - (days_old / 30))  # Favor recent videos

            views = video.get("views", 0)
            likes = video.get("likes", 0)
            trending_score = (views + likes * 2) * recency_multiplier
            video["trending_score"] = trending_score

        # Sort by trending score
        sorted_videos = sorted(all_videos, key=lambda x: x.get("trending_score", 0), reverse=True)
        return sorted_videos[:limit]

    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get user leaderboard by video count and total views"""
        metadata = self.load_metadata()
        user_stats = {}

        for user_id, user_videos in metadata.items():
            total_views = sum(video.get("views", 0) for video in user_videos)
            total_likes = sum(video.get("likes", 0) for video in user_videos)

            username = "Unknown"
            if user_videos:
                username = user_videos[0].get("username", "Unknown")

            user_stats[user_id] = {
                "username": username,
                "video_count": len(user_videos),
                "total_views": total_views,
                "total_likes": total_likes
            }

        # Sort by video count, then by total views
        sorted_users = sorted(
            user_stats.values(),
            key=lambda x: (x["video_count"], x["total_views"]),
            reverse=True
        )

        return sorted_users[:limit]

    def add_link(self, user_id: int, username: str, url: str, title: str = "", description: str = "", tags: List[str] = None) -> str:
        """Add a link to metadata"""
        metadata = self.load_metadata()

        # Generate unique link ID
        link_id = f"link_{user_id}_{int(datetime.now().timestamp())}"

        # Create link entry
        link_entry = {
            "link_id": link_id,
            "user_id": user_id,
            "username": username,
            "url": url,
            "title": title or self.extract_title_from_url(url),
            "description": description,
            "tags": tags or [],
            "category": "Links",
            "upload_date": datetime.now().isoformat(),
            "views": 0,
            "likes": 0,
            "type": "link",
            "domain": self.extract_domain(url),
            "is_video_link": self.is_video_url(url)
        }

        # Add to metadata
        if str(user_id) not in metadata:
            metadata[str(user_id)] = []

        metadata[str(user_id)].append(link_entry)

        # Save metadata
        self.save_metadata(metadata)

        logger.info(f"Added link {link_id} for user {user_id}")
        return link_id

    def extract_title_from_url(self, url: str) -> str:
        """Extract title from URL"""
        try:
            import re
            # Extract filename or last part of URL
            title = url.split('/')[-1]
            if '?' in title:
                title = title.split('?')[0]
            if '.' in title:
                title = title.rsplit('.', 1)[0]
            # Clean up title
            title = re.sub(r'[_-]', ' ', title)
            title = title.title()
            return title or "Untitled Link"
        except:
            return "Untitled Link"

    def extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except:
            return "unknown"

    def is_video_url(self, url: str) -> bool:
        """Check if URL is likely a video"""
        video_domains = ['youtube.com', 'youtu.be', 'vimeo.com', 'dailymotion.com', 'twitch.tv']
        video_extensions = ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm']

        url_lower = url.lower()
        return any(domain in url_lower for domain in video_domains) or any(ext in url_lower for ext in video_extensions)

    def get_user_links(self, user_id: int) -> List[Dict]:
        """Get all links for a specific user"""
        metadata = self.load_metadata()
        user_items = metadata.get(str(user_id), [])
        return [item for item in user_items if item.get("type") == "link"]

    def search_all_content(self, query: str, user_id: int = None) -> Dict[str, List[Dict]]:
        """Search both videos and links"""
        metadata = self.load_metadata()
        results = {"videos": [], "links": []}
        query_lower = query.lower()

        users_to_search = [str(user_id)] if user_id else metadata.keys()

        for uid in users_to_search:
            user_items = metadata.get(uid, [])
            for item in user_items:
                # Search in title/file_name
                title = item.get("file_name") or item.get("title", "")
                if query_lower in title.lower():
                    if item.get("type") == "link":
                        results["links"].append(item)
                    else:
                        results["videos"].append(item)
                    continue

                # Search in description
                if query_lower in item.get("description", "").lower():
                    if item.get("type") == "link":
                        results["links"].append(item)
                    else:
                        results["videos"].append(item)
                    continue

                # Search in tags
                tags = item.get("tags", [])
                if any(query_lower in tag.lower() for tag in tags):
                    if item.get("type") == "link":
                        results["links"].append(item)
                    else:
                        results["videos"].append(item)
                    continue

                # Search in URL for links
                if item.get("type") == "link" and query_lower in item.get("url", "").lower():
                    results["links"].append(item)

        return results

    def get_content_by_domain(self, domain: str) -> List[Dict]:
        """Get all links from a specific domain"""
        metadata = self.load_metadata()
        results = []

        for user_items in metadata.values():
            for item in user_items:
                if (item.get("type") == "link" and 
                    item.get("domain", "").lower() == domain.lower()):
                    results.append(item)

        return results

    def get_video_links(self) -> List[Dict]:
        """Get all video links (YouTube, Vimeo, etc.)"""
        metadata = self.load_metadata()
        results = []

        for user_items in metadata.values():
            for item in user_items:
                if (item.get("type") == "link" and 
                    item.get("is_video_link")):
                    results.append(item)

        return results

    def add_bookmark(self, user_id: int, content_id: str, bookmark_type: str = "video") -> bool:
        """Add a bookmark for a user"""
        bookmarks_file = self.metadata_file.replace("videos.json", "bookmarks.json")

        try:
            with open(bookmarks_file, 'r', encoding='utf-8') as f:
                bookmarks = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            bookmarks = {}

        user_key = str(user_id)
        if user_key not in bookmarks:
            bookmarks[user_key] = []

        bookmark_entry = {
            "content_id": content_id,
            "type": bookmark_type,
            "bookmarked_date": datetime.now().isoformat()
        }

        # Check if already bookmarked
        for bookmark in bookmarks[user_key]:
            if bookmark["content_id"] == content_id:
                return False  # Already bookmarked

        bookmarks[user_key].append(bookmark_entry)

        try:
            with open(bookmarks_file, 'w', encoding='utf-8') as f:
                json.dump(bookmarks, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Error saving bookmarks: {e}")
            return False

    def get_user_bookmarks(self, user_id: int) -> List[Dict]:
        """Get all bookmarks for a user"""
        bookmarks_file = self.metadata_file.replace("videos.json", "bookmarks.json")

        try:
            with open(bookmarks_file, 'r', encoding='utf-8') as f:
                bookmarks = json.load(f)
            user_bookmarks = bookmarks.get(str(user_id), [])

            # Get full content details for each bookmark
            full_bookmarks = []
            for bookmark in user_bookmarks:
                content_id = bookmark["content_id"]
                if bookmark["type"] == "video":
                    content = self.get_video_by_id(content_id)
                else:
                    content = self.get_link_by_id(content_id)

                if content:
                    content["bookmarked_date"] = bookmark["bookmarked_date"]
                    full_bookmarks.append(content)

            return full_bookmarks
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def get_link_by_id(self, link_id: str) -> Optional[Dict]:
        """Get a specific link by ID"""
        metadata = self.load_metadata()

        for user_items in metadata.values():
            for item in user_items:
                if item.get("link_id") == link_id:
                    return item

        return None

    def create_playlist(self, user_id: int, playlist_name: str) -> Optional[str]:
        """Create a new playlist"""
        # Load playlists metadata
        playlists_file = self.metadata_file.replace("videos.json", "playlists.json")

        try:
            with open(playlists_file, 'r', encoding='utf-8') as f:
                playlists = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            playlists = {}

        # Generate playlist ID
        playlist_id = f"pl_{user_id}_{int(datetime.now().timestamp())}"

        # Create playlist entry
        playlist_entry = {
            "playlist_id": playlist_id,
            "user_id": user_id,
            "name": playlist_name,
            "created_date": datetime.now().isoformat(),
            "videos": [],
            "links": []
        }

        # Add to playlists
        if str(user_id) not in playlists:
            playlists[str(user_id)] = []

        playlists[str(user_id)].append(playlist_entry)

        # Save playlists
        try:
            with open(playlists_file, 'w', encoding='utf-8') as f:
                json.dump(playlists, f, indent=2, ensure_ascii=False)
            return playlist_id
        except Exception as e:
            logger.error(f"Error saving playlists: {e}")
            return None

    def get_user_playlists(self, user_id: int) -> List[Dict]:
        """Get all playlists for a user"""
        playlists_file = self.metadata_file.replace("videos.json", "playlists.json")

        try:
            with open(playlists_file, 'r', encoding='utf-8') as f:
                playlists = json.load(f)
            return playlists.get(str(user_id), [])
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def get_playlist_by_id(self, playlist_id: str) -> Optional[Dict]:
        """Get a playlist by ID"""
        playlists_file = self.metadata_file.replace("videos.json", "playlists.json")

        try:
            with open(playlists_file, 'r', encoding='utf-8') as f:
                playlists = json.load(f)

            for user_playlists in playlists.values():
                for playlist in user_playlists:
                    if playlist.get("playlist_id") == playlist_id:
                        return playlist
        except (FileNotFoundError, json.JSONDecodeError):
            pass

        return None

    def add_video_to_playlist(self, user_id: int, playlist_id: str, video_id: str) -> bool:
        """Add a video to a playlist"""
        playlists_file = self.metadata_file.replace("videos.json", "playlists.json")

        try:
            with open(playlists_file, 'r', encoding='utf-8') as f:
                playlists = json.load(f)

            # Find and update playlist
            for user_playlists in playlists.values():
                for playlist in user_playlists:
                    if (playlist.get("playlist_id") == playlist_id and 
                        playlist.get("user_id") == user_id):
                        if video_id not in playlist.get("videos", []):
                            playlist["videos"].append(video_id)

                            # Save updated playlists
                            with open(playlists_file, 'w', encoding='utf-8') as f:
                                json.dump(playlists, f, indent=2, ensure_ascii=False)
                            return True

        except Exception as e:
            logger.error(f"Error updating playlist: {e}")

        return False

    def add_link_to_playlist(self, user_id: int, playlist_id: str, link_id: str) -> bool:
        """Add a link to a playlist"""
        playlists_file = self.metadata_file.replace("videos.json", "playlists.json")

        try:
            with open(playlists_file, 'r', encoding='utf-8') as f:
                playlists = json.load(f)

            # Find and update playlist
            for user_playlists in playlists.values():
                for playlist in user_playlists:
                    if (playlist.get("playlist_id") == playlist_id and 
                        playlist.get("user_id") == user_id):
                        if "links" not in playlist:
                            playlist["links"] = []
                        if link_id not in playlist.get("links", []):
                            playlist["links"].append(link_id)

                            # Save updated playlists
                            with open(playlists_file, 'w', encoding='utf-8') as f:
                                json.dump(playlists, f, indent=2, ensure_ascii=False)
                            return True

        except Exception as e:
            logger.error(f"Error updating playlist: {e}")

        return False

    def mirror_video(self, original_video_id: str, new_user_id: int, new_username: str) -> Optional[str]:
        """Create a mirror/duplicate of an existing video"""
        try:
            # Get original video
            original_video = self.get_video_by_id(original_video_id)
            if not original_video:
                return None

            # Generate new video ID for mirror
            mirror_video_id = f"{new_user_id}_{int(datetime.now().timestamp())}"

            # Create mirror video entry with same content but new IDs
            mirror_video = {
                "video_id": mirror_video_id,
                "user_id": new_user_id,
                "username": new_username,
                "file_id": original_video["file_id"],  # Same file reference
                "file_name": f"[MIRROR] {original_video.get('file_name', 'Unknown')}",
                "file_size": original_video.get("file_size", 0),
                "channel_message_id": original_video.get("channel_message_id"),  # Same channel message
                "upload_date": datetime.now().isoformat(),
                "views": 0,  # Reset views for mirror
                "description": original_video.get("description", ""),
                "tags": original_video.get("tags", []).copy(),
                "category": original_video.get("category", "General"),
                "likes": 0,  # Reset likes for mirror
                "duration": original_video.get("duration", 0),
                "thumbnail_id": original_video.get("thumbnail_id"),
                "quality": original_video.get("quality", "Unknown"),
                "is_mirror": True,
                "original_id": original_video_id,
                "original_user": original_video.get("username", "Unknown")
            }

            # Add mirror to metadata
            metadata = self.load_metadata()
            if str(new_user_id) not in metadata:
                metadata[str(new_user_id)] = []

            metadata[str(new_user_id)].append(mirror_video)

            # Save metadata
            self.save_metadata(metadata)

            logger.info(f"Created video mirror {mirror_video_id} from {original_video_id}")
            return mirror_video_id

        except Exception as e:
            logger.error(f"Error creating video mirror: {e}")
            return None

    def mirror_link(self, original_link_id: str, new_user_id: int, new_username: str) -> Optional[str]:
        """Create a mirror/duplicate of an existing link"""
        try:
            # Get original link
            original_link = self.get_link_by_id(original_link_id)
            if not original_link:
                return None

            # Generate new link ID for mirror
            mirror_link_id = f"link_{new_user_id}_{int(datetime.now().timestamp())}"

            # Create mirror link entry with same content but new IDs
            mirror_link = {
                "link_id": mirror_link_id,
                "user_id": new_user_id,
                "username": new_username,
                "url": original_link["url"],  # Same URL
                "title": f"[MIRROR] {original_link.get('title', 'Unknown')}",
                "description": original_link.get("description", ""),
                "tags": original_link.get("tags", []).copy(),
                "category": "Links",
                "upload_date": datetime.now().isoformat(),
                "views": 0,  # Reset views for mirror
                "likes": 0,  # Reset likes for mirror
                "type": "link",
                "domain": original_link.get("domain", "unknown"),
                "is_video_link": original_link.get("is_video_link", False),
                "is_mirror": True,
                "original_id": original_link_id,
                "original_user": original_link.get("username", "Unknown")
            }

            # Add mirror to metadata
            metadata = self.load_metadata()
            if str(new_user_id) not in metadata:
                metadata[str(new_user_id)] = []

            metadata[str(new_user_id)].append(mirror_link)

            # Save metadata
            self.save_metadata(metadata)

            logger.info(f"Created link mirror {mirror_link_id} from {original_link_id}")
            return mirror_link_id

        except Exception as e:
            logger.error(f"Error creating link mirror: {e}")
            return None

    def get_mirrors_of_content(self, original_content_id: str) -> List[Dict]:
        """Get all mirrors of a specific content"""
        metadata = self.load_metadata()
        mirrors = []

        for user_items in metadata.values():
            for item in user_items:
                if item.get("original_id") == original_content_id and item.get("is_mirror"):
                    mirrors.append(item)

        return mirrors

    def get_user_mirrors(self, user_id: int) -> List[Dict]:
        """Get all mirrors created by a user"""
        user_items = self.get_user_videos(user_id) + self.get_user_links(user_id)
        return [item for item in user_items if item.get("is_mirror")]

    def create_bot_mirror(self, user_id: int) -> Optional[str]:
        """Create a new bot mirror for a user"""
        try:
            metadata = self.load_metadata()
            
            # Check if user already has a bot mirror
            user_key = f"bot_mirrors_{user_id}"
            if user_key in metadata:
                return None  # Already has a mirror
            
            # Generate mirror ID
            mirror_id = f"bot_{user_id}_{int(datetime.now().timestamp())}"
            
            # Create bot mirror entry
            bot_mirror = {
                "mirror_id": mirror_id,
                "user_id": user_id,
                "created_date": datetime.now().isoformat(),
                "bot_token": None,
                "channel_id": None,
                "bot_username": None,
                "is_running": False,
                "video_count": 0,
                "link_count": 0,
                "last_activity": None
            }
            
            # Save bot mirror
            metadata[user_key] = bot_mirror
            self.save_metadata(metadata)
            
            logger.info(f"Created bot mirror {mirror_id} for user {user_id}")
            return mirror_id
            
        except Exception as e:
            logger.error(f"Error creating bot mirror: {e}")
            return None

    def get_bot_mirror(self, user_id: int) -> Optional[Dict]:
        """Get bot mirror info for a user"""
        try:
            metadata = self.load_metadata()
            user_key = f"bot_mirrors_{user_id}"
            return metadata.get(user_key)
        except Exception as e:
            logger.error(f"Error getting bot mirror: {e}")
            return None

    def set_mirror_token(self, user_id: int, token: str) -> bool:
        """Set bot token for user's mirror"""
        try:
            metadata = self.load_metadata()
            user_key = f"bot_mirrors_{user_id}"
            
            if user_key not in metadata:
                return False
            
            # Validate token format (basic check)
            if not token or len(token) < 20:
                return False
            
            metadata[user_key]["bot_token"] = token
            self.save_metadata(metadata)
            
            logger.info(f"Set bot token for mirror {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error setting mirror token: {e}")
            return False

    def set_mirror_channel(self, user_id: int, channel_id: str) -> bool:
        """Set storage channel for user's mirror"""
        try:
            metadata = self.load_metadata()
            user_key = f"bot_mirrors_{user_id}"
            
            if user_key not in metadata:
                return False
            
            # Validate channel ID format
            try:
                channel_id_int = int(channel_id)
                metadata[user_key]["channel_id"] = channel_id_int
            except ValueError:
                return False
            
            self.save_metadata(metadata)
            
            logger.info(f"Set channel for mirror {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error setting mirror channel: {e}")
            return False

    async def start_mirror_bot(self, user_id: int) -> bool:
        """Start a user's mirror bot"""
        try:
            metadata = self.load_metadata()
            user_key = f"bot_mirrors_{user_id}"
            
            if user_key not in metadata:
                return False
            
            mirror_info = metadata[user_key]
            
            if not mirror_info.get("bot_token") or not mirror_info.get("channel_id"):
                return False
            
            # Here you would actually start the bot instance
            # For now, we'll just mark it as running
            mirror_info["is_running"] = True
            mirror_info["last_activity"] = datetime.now().isoformat()
            
            # In a real implementation, you would:
            # 1. Create a new bot instance with the user's token
            # 2. Start it in a separate process/thread
            # 3. Monitor its status
            
            self.save_metadata(metadata)
            
            logger.info(f"Started mirror bot for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error starting mirror bot: {e}")
            return False

    def stop_mirror_bot(self, user_id: int) -> bool:
        """Stop a user's mirror bot"""
        try:
            metadata = self.load_metadata()
            user_key = f"bot_mirrors_{user_id}"
            
            if user_key not in metadata:
                return False
            
            mirror_info = metadata[user_key]
            
            if not mirror_info.get("is_running"):
                return False
            
            # Here you would actually stop the bot instance
            mirror_info["is_running"] = False
            mirror_info["last_activity"] = datetime.now().isoformat()
            
            self.save_metadata(metadata)
            
            logger.info(f"Stopped mirror bot for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error stopping mirror bot: {e}")
            return False

    def get_all_bot_mirrors(self) -> List[Dict]:
        """Get all bot mirrors"""
        try:
            metadata = self.load_metadata()
            mirrors = []
            
            for key, value in metadata.items():
                if key.startswith("bot_mirrors_") and isinstance(value, dict):
                    mirrors.append(value)
            
            return mirrors
            
        except Exception as e:
            logger.error(f"Error getting all bot mirrors: {e}")
            return []
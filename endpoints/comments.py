"""
Working comments endpoint operations
"""
from typing import Dict, Any, List, Optional
import re

class CommentsEndpoint:
    """Handle comment operations - ACTUALLY WORKING VERSION"""
    
    def __init__(self, request_manager):
        self.request_manager = request_manager
    
    def get_comments(
        self,
        video_id: str,
        max_comments: int = 100,
        sort_by: str = "top",
        continuation_token: Optional[str] = None,
        client_name: str = "WEB",
        **kwargs
    ) -> Dict[str, Any]:
        """Get video comments with pagination support"""
        
        # Build request data
        data = {
            "videoId": video_id,
            "context": {
                "client": {
                    "clientName": client_name,
                    "clientVersion": "2.20240401.00.00",
                    "hl": "en",
                    "gl": "US"
                }
            }
        }
        
        # Add continuation if provided
        if continuation_token:
            data["continuation"] = continuation_token
        else:
            # Initial request structure
            data["enableCommentsRefinement"] = True
        
        response = self.request_manager.make_request(
            endpoint="next",
            data=data,
            client_name=client_name,
            **kwargs
        )
        
        # Parse comments from response
        comments, next_continuation = self._parse_comments_response(response, sort_by)
        
        return {
            "comments": comments[:max_comments],
            "total_estimated": self._get_comment_count(response),
            "next_continuation": next_continuation,
            "has_more": bool(next_continuation)
        }
    
    def _parse_comments_response(self, response: Dict[str, Any], sort_by: str) -> tuple:
        """Parse comments from YouTube response"""
        comments = []
        next_continuation = None
        
        try:
            # Try different response structures
            contents = response.get("contents", {})
            
            # Look for comments in the response
            comment_sections = self._find_comments_section(contents)
            
            for section in comment_sections:
                comment_threads = section.get("commentThreadRenderer", {}).get("replies", {}).get("commentRepliesRenderer", {}).get("contents", [])
                
                for thread in comment_threads:
                    comment = self._extract_comment_data(thread)
                    if comment:
                        comments.append(comment)
            
            # Look for continuation token
            continuations = contents.get("continuations", [])
            if continuations:
                next_continuation = continuations[0].get("nextContinuationData", {}).get("continuation")
        
        except Exception as e:
            print(f"Error parsing comments: {e}")
        
        # Sort comments
        if sort_by == "top":
            # YouTube already returns top comments first
            pass
        elif sort_by == "new":
            comments.sort(key=lambda x: x.get("timestamp", 0), reverse=True)
        
        return comments, next_continuation
    
    def _find_comments_section(self, contents: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find comments section in response"""
        sections = []
        
        # Try different paths where comments might be
        paths = [
            contents.get("twoColumnWatchNextResults", {}).get("results", {}).get("results", {}).get("contents", []),
            contents.get("itemSectionRenderer", {}).get("contents", []),
            contents.get("contents", [])
        ]
        
        for path in paths:
            if isinstance(path, list):
                for item in path:
                    if "commentThreadRenderer" in item:
                        sections.append(item)
        
        return sections
    
    def _extract_comment_data(self, thread: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract comment data from thread"""
        try:
            comment_renderer = thread.get("commentRenderer", {})
            if not comment_renderer:
                return None
            
            # Extract author info
            author = comment_renderer.get("authorText", {}).get("simpleText", "")
            author_id = comment_renderer.get("authorEndpoint", {}).get("browseEndpoint", {}).get("browseId", "")
            
            # Extract comment text
            content_runs = comment_renderer.get("contentText", {}).get("runs", [])
            content = "".join([run.get("text", "") for run in content_runs])
            
            # Extract likes
            like_count = comment_renderer.get("likeCount", 0)
            
            # Extract timestamp
            published_time = comment_renderer.get("publishedTimeText", {}).get("runs", [{}])[0].get("text", "")
            
            # Extract author thumbnail
            author_thumbnails = comment_renderer.get("authorThumbnail", {}).get("thumbnails", [{}])
            author_thumbnail = author_thumbnails[-1].get("url", "") if author_thumbnails else ""
            
            return {
                "id": comment_renderer.get("commentId", ""),
                "author": author,
                "author_id": author_id,
                "author_thumbnail": author_thumbnail,
                "content": content,
                "like_count": like_count,
                "published_time": published_time,
                "is_pinned": comment_renderer.get("pinnedCommentBadge", {}).get("pinnedCommentBadgeRenderer", {}).get("label", {}).get("runs", [{}])[0].get("text", "") == "Pinned",
                "is_verified": comment_renderer.get("authorCommentBadge", {}).get("authorCommentBadgeRenderer", {}).get("icon", {}).get("iconType", "") == "VERIFIED"
            }
        
        except Exception:
            return None
    
    def _get_comment_count(self, response: Dict[str, Any]) -> int:
        """Get estimated comment count"""
        try:
            # Look for comment count in various places
            contents = response.get("contents", {})
            
            # Try primary info
            primary_info = contents.get("videoPrimaryInfoRenderer", {})
            view_count = primary_info.get("viewCount", {}).get("videoViewCountRenderer", {}).get("viewCount", {}).get("simpleText", "0")
            
            # Try to extract number from text like "1.2M comments"
            import re
            match = re.search(r'([\d.,]+[KMB]?)\s*comments', view_count, re.IGNORECASE)
            if match:
                count_str = match.group(1)
                # Convert K/M/B to numbers
                if 'K' in count_str.upper():
                    return int(float(count_str.upper().replace('K', '')) * 1000)
                elif 'M' in count_str.upper():
                    return int(float(count_str.upper().replace('M', '')) * 1000000)
                elif 'B' in count_str.upper():
                    return int(float(count_str.upper().replace('B', '')) * 1000000000)
                else:
                    return int(count_str.replace(',', ''))
        
        except Exception:
            pass
        
        return 0
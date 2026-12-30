from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseSocialPublisher(ABC):
    """Lớp trừu tượng cho Publisher từng nền tảng mạng xã hội."""
    platform_code = "BASE"

    def __init__(self, account):
        self.account = account

    @abstractmethod
    def publish(
        self,
        video_path: str,
        title: str,
        caption: str = "",
        hashtags: str = "",
        product_info: Optional[Dict[str, Any]] = None,
        extra_params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Thực hiện đăng tải video lên nền tảng.
        Trả về dictionary kết quả:
        {
            "success": True / False,
            "post_id": "...",
            "post_url": "...",
            "message": "...",
            "product_attached": True / False,
            "error": "..."
        }
        """
        pass

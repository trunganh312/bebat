#!/usr/bin/env python3
"""
Script hỗ trợ lấy Google OAuth 2.0 Refresh Token & kết nối kênh YouTube cho Bebat Platform.
Dùng để upload video ngắn (YouTube Shorts) tự động bằng YouTube Data API v3.
"""
import os
import sys
import json
import urllib.parse
import requests

# Setup Django Environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bebat.settings")

try:
    import django
    django.setup()
    from apps.publishing.models import SocialAccount, SocialPlatform
    from apps.core.models import BrandProfile
    DJANGO_AVAILABLE = True
except Exception:
    DJANGO_AVAILABLE = False

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly"
]

REDIRECT_URI = "https://developers.google.com/oauthplayground"


def print_banner():
    print("=" * 70)
    print("🎬 BEBAT PLATFORM - HƯỚNG DẪN & KẾT NỐI YOUTUBE DATA API V3 SHORTS")
    print("=" * 70)


def generate_auth_url(client_id: str) -> str:
    params = {
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent"
    }
    return f"https://accounts.google.com/o/oauth2/v2/auth?{urllib.parse.urlencode(params)}"


def exchange_code_for_token(client_id: str, client_secret: str, code: str):
    token_url = "https://oauth2.googleapis.com/token"
    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code.strip(),
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI
    }
    res = requests.post(token_url, data=payload, timeout=20)
    return res.status_code, res.json()


def get_channel_info(access_token: str):
    url = "https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&mine=true"
    headers = {"Authorization": f"Bearer {access_token}"}
    res = requests.get(url, headers=headers, timeout=15)
    if res.status_code == 200:
        items = res.json().get("items", [])
        if items:
            ch = items[0]
            snip = ch.get("snippet", {})
            stats = ch.get("statistics", {})
            return {
                "id": ch.get("id"),
                "title": snip.get("title"),
                "subscribers": stats.get("subscriberCount", 0),
                "video_count": stats.get("videoCount", 0),
                "custom_url": snip.get("customUrl", "")
            }
    return None


def main():
    print_banner()

    client_id = input("\n👉 Nhập Google Client ID (từ Google Cloud Console): ").strip()
    if not client_id:
        print("❌ Lỗi: Client ID không được để trống!")
        return

    client_secret = input("👉 Nhập Google Client Secret: ").strip()
    if not client_secret:
        print("❌ Lỗi: Client Secret không được để trống!")
        return

    auth_url = generate_auth_url(client_id)
    print("\n" + "-" * 70)
    print("🔗 BƯỚC 1: Mở đường link sau trên trình duyệt để cấp quyền cho kênh YouTube:")
    print("-" * 70)
    print(auth_url)
    print("-" * 70)
    print("💡 Sau khi đăng nhập và bấm 'Cho phép (Allow)', trình duyệt sẽ chuyển hướng")
    print("   sang Google OAuth Playground kèm mã code ở thanh địa chỉ URL:")
    print("   (VD: https://developers.google.com/oauthplayground/?code=4/0Ab8RN6...)")
    print("-" * 70)

    auth_code = input("\n👉 BƯỚC 2: Dán Authorization Code (hoặc toàn bộ URL chuyển hướng) vào đây: ").strip()
    if "code=" in auth_code:
        parsed = urllib.parse.urlparse(auth_code)
        qs = urllib.parse.parse_qs(parsed.query)
        auth_code = qs.get("code", [auth_code])[0]

    if not auth_code:
        print("❌ Lỗi: Chưa nhập mã xác thực!")
        return

    print("\n⏳ Đang trao đổi mã lấy Refresh Token vĩnh viễn từ Google...")
    status_code, token_data = exchange_code_for_token(client_id, client_secret, auth_code)

    if status_code != 200:
        print(f"❌ Lỗi đổi token ({status_code}): {json.dumps(token_data, ensure_ascii=False, indent=2)}")
        return

    refresh_token = token_data.get("refresh_token")
    access_token = token_data.get("access_token")

    if not refresh_token:
        print("⚠️ Cảnh báo: Google không trả về Refresh Token mới (có thể do tài khoản đã cấp quyền trước đó).")
        print("💡 Khắc phục: Vào https://myaccount.google.com/permissions hủy quyền ứng dụng rồi chạy lại script này.")

    print("\n" + "=" * 70)
    print("🎉 LẤY THÔNG TIN XÁC THỰC YOUTUBE THÀNH CÔNG!")
    print("=" * 70)
    print(f"• Client ID     : {client_id}")
    print(f"• Client Secret : {client_secret[:8]}******")
    print(f"• Refresh Token : {refresh_token}")
    print(f"• Access Token  : {access_token[:20]}...")

    channel = get_channel_info(access_token) if access_token else None
    if channel:
        print(f"• Kênh YouTube  : {channel['title']} (ID: {channel['id']})")
        print(f"• Số lượng Subs : {int(channel['subscribers']):,} người đăng ký")
        print(f"• Link Kênh     : https://youtube.com/{channel['custom_url'] or ('channel/' + channel['id'])}")

    # Lưu tự động vào cơ sở dữ liệu nếu có Django
    if DJANGO_AVAILABLE:
        save_db = input("\n👉 Bạn có muốn lưu trực tiếp vào Bebat Platform không? (Y/n): ").strip().lower()
        if save_db in ("", "y", "yes"):
            profile = BrandProfile.objects.filter(is_active=True).first()
            acc, _ = SocialAccount.objects.get_or_create(
                platform=SocialPlatform.YOUTUBE,
                profile=profile,
                defaults={"name": f"Kênh YouTube {channel['title'] if channel else ''}"}
            )
            acc.api_key = client_id
            acc.api_secret = client_secret
            if refresh_token:
                acc.refresh_token = refresh_token
            if access_token:
                acc.access_token = access_token
            if channel:
                acc.account_id = channel["id"]
                acc.name = f"Kênh {channel['title']}"
                extra = acc.extra_data or {}
                extra["channel_name"] = channel["title"]
                extra["channel_id"] = channel["id"]
                extra["subscribers"] = channel["subscribers"]
                extra["video_count"] = channel["video_count"]
                acc.extra_data = extra
            acc.is_active = True
            acc.is_verified = True
            acc.save()
            print("✅ Đã lưu cấu hình Kênh YouTube vào Bebat Platform thành công! Mở http://localhost:3008/channels để xem.")

    print("\nHoàn tất! Hệ thống sẵn sàng đăng video Shorts tự động lên YouTube.")


if __name__ == "__main__":
    main()

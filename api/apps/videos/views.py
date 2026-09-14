import os
import time
import uuid
import threading
import subprocess
from django.conf import settings
from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action

from .models import VideoRaw, VideoScript, VideoCampaign, VideoRendered, VideoFlow, VideoJob
from .serializers import (
    VideoRawSerializer, VideoScriptSerializer, VideoCampaignSerializer,
    VideoRenderedSerializer, VideoFlowSerializer, VideoJobSerializer
)
from .services import (
    generate_gemini_script_with_brand, generate_tts_audio,
    remix_videos_to_tiktok_format, get_duration,
    download_tiktok_no_watermark, crawl_niche_videos, execute_sleep_flow,
    crawl_competitor_channel, job_executor, execute_remix_job, execute_crawl_job,
    execute_tiktok_download_and_remix_job
)
from .content_engine import (
    CONTENT_PILLARS, get_all_preset_topics,
    generate_unlimited_content_ideas, generate_full_script_with_hook
)
from apps.core.models import get_dynamic_constant
from apps.core.constants import DEFAULT_COMPETITOR_CHANNEL

class VideoRawViewSet(viewsets.ModelViewSet):
    serializer_class = VideoRawSerializer

    def get_queryset(self):
        qs = VideoRaw.objects.filter(is_active=True).order_by("-created_at")
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(source_url__icontains=search))
        return qs

    def perform_create(self, serializer):
        instance = serializer.save()
        if instance.file and os.path.exists(instance.file.path):
            try:
                dur = get_duration(instance.file.path)
                instance.duration = dur
                instance.save(update_fields=["duration"])
            except Exception:
                pass

    def perform_destroy(self, instance):
        try:
            if instance.file and os.path.exists(instance.file.path):
                os.remove(instance.file.path)
        except Exception:
            pass
        instance.delete()

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        total = VideoRaw.objects.filter(is_active=True).count()
        return Response({"total": total})

    @action(detail=False, methods=["post"], url_path="bulk-delete")
    def bulk_delete(self, request):
        ids = request.data.get("ids", [])
        if not ids:
            return Response({"error": "Vui lòng chọn ít nhất một clip để xóa!"}, status=status.HTTP_400_BAD_REQUEST)
        
        items = VideoRaw.objects.filter(id__in=ids)
        deleted_count = 0
        for item in items:
            try:
                if item.file and os.path.exists(item.file.path):
                    os.remove(item.file.path)
            except Exception:
                pass
            item.delete()
            deleted_count += 1
        
        return Response({"message": f"Đã xóa thành công {deleted_count} video footage khỏi kho!"})

    @action(detail=True, methods=["post"], url_path="trim")
    def trim(self, request, pk=None):
        """
        Cắt video trực tiếp:
        - start_time: giây bắt đầu
        - end_time: giây kết thúc
        - replace_original: nếu True thì cắt là BỎ LUÔN phần thừa, ghi đè file gốc. Nếu False thì lưu clip mới.
        """
        instance = self.get_object()
        if not instance.file or not os.path.exists(instance.file.path):
            return Response({"error": "File video không tồn tại trên hệ thống!"}, status=status.HTTP_404_NOT_FOUND)

        try:
            start_time = float(request.data.get("start_time", 0.0))
            end_time = float(request.data.get("end_time", instance.duration))
        except (ValueError, TypeError):
            return Response({"error": "Thời gian start_time và end_time không hợp lệ!"}, status=status.HTTP_400_BAD_REQUEST)

        if start_time < 0:
            start_time = 0.0
        if end_time <= start_time:
            return Response({"error": "Thời gian kết thúc phải lớn hơn thời gian bắt đầu!"}, status=status.HTTP_400_BAD_REQUEST)

        replace_original = request.data.get("replace_original", True)

        src_path = instance.file.path
        dir_name = os.path.dirname(src_path)
        base_name = os.path.basename(src_path)
        tmp_trimmed = os.path.join(dir_name, f"trimmed_{int(time.time())}_{base_name}")

        duration = end_time - start_time
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(start_time),
            "-i", src_path,
            "-t", str(duration),
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
            "-c:a", "aac", "-b:a", "128k",
            tmp_trimmed
        ]
        try:
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        except Exception as e:
            return Response({"error": f"Lỗi FFmpeg khi cắt video: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        if not os.path.exists(tmp_trimmed) or os.path.getsize(tmp_trimmed) == 0:
            return Response({"error": "Không tạo được file video sau khi cắt!"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        new_duration = get_duration(tmp_trimmed)

        if replace_original:
            # Cắt là bỏ luôn: Thay thế hoàn toàn file gốc
            os.replace(tmp_trimmed, src_path)
            instance.duration = new_duration
            instance.save(update_fields=["duration", "updated_at"])
            ser = self.get_serializer(instance)
            return Response({
                "message": f"✂️ Đã cắt và bỏ luôn đoạn thừa thành công! Thời lượng mới: {new_duration:.1f}s.",
                "video": ser.data
            })
        else:
            rel_p = os.path.relpath(tmp_trimmed, settings.BASE_DIR / "media")
            new_v = VideoRaw.objects.create(
                title=f"[Đã cắt] {instance.title}",
                file=rel_p,
                duration=new_duration,
                category=instance.category,
                source_url=instance.source_url
            )
            ser = self.get_serializer(new_v)
            return Response({
                "message": f"✂️ Đã cắt thành clip mới thành công! Thời lượng: {new_duration:.1f}s.",
                "video": ser.data
            })


class VideoScriptViewSet(viewsets.ModelViewSet):
    queryset = VideoScript.objects.all()
    serializer_class = VideoScriptSerializer


class VideoCampaignViewSet(viewsets.ModelViewSet):
    queryset = VideoCampaign.objects.all()
    serializer_class = VideoCampaignSerializer


class VideoRenderedViewSet(viewsets.ModelViewSet):
    serializer_class = VideoRenderedSerializer

    def get_queryset(self):
        qs = VideoRendered.objects.all().order_by("-created_at")
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(caption__icontains=search))
        is_pub = self.request.query_params.get("is_published")
        if is_pub == "true":
            qs = qs.filter(is_published=True)
        elif is_pub == "false":
            qs = qs.filter(is_published=False)
        return qs

    def perform_destroy(self, instance):
        try:
            if instance.file and os.path.exists(instance.file.path):
                os.remove(instance.file.path)
            if instance.audio_file and os.path.exists(instance.audio_file.path):
                os.remove(instance.audio_file.path)
        except Exception:
            pass
        instance.delete()

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        total = VideoRendered.objects.count()
        published = VideoRendered.objects.filter(is_published=True).count()
        unpublished = total - published
        return Response({
            "total": total,
            "published": published,
            "unpublished": unpublished
        })

    @action(detail=True, methods=["post"], url_path="toggle-publish")
    def toggle_publish(self, request, pk=None):
        video = self.get_object()
        video.is_published = not video.is_published
        video.save(update_fields=["is_published"])
        return Response({
            "message": f"Đã đánh dấu video {'ĐÃ ĐĂNG' if video.is_published else 'CHƯA ĐĂNG'} TikTok!",
            "is_published": video.is_published
        })

    @action(detail=False, methods=["post"], url_path="bulk-delete")
    def bulk_delete(self, request):
        ids = request.data.get("ids", [])
        if not ids:
            return Response({"error": "Vui lòng chọn ít nhất một video để xóa!"}, status=status.HTTP_400_BAD_REQUEST)
        
        items = VideoRendered.objects.filter(id__in=ids)
        deleted_count = 0
        for item in items:
            try:
                if item.file and os.path.exists(item.file.path):
                    os.remove(item.file.path)
            except Exception:
                pass
            item.delete()
            deleted_count += 1
        return Response({"message": f"Đã xóa thành công {deleted_count} video thành phẩm khỏi kho!"})

    @action(detail=True, methods=["post"], url_path="trim")
    def trim(self, request, pk=None):
        """
        Cắt video thành phẩm (Video đã cook) trực tiếp:
        - start_time: giây bắt đầu
        - end_time: giây kết thúc
        - replace_original: nếu True thì cắt là BỎ LUÔN phần thừa, ghi đè file gốc. Nếu False thì lưu thành video cook mới.
        """
        instance = self.get_object()
        if not instance.file or not os.path.exists(instance.file.path):
            return Response({"error": "File video thành phẩm không tồn tại trên hệ thống!"}, status=status.HTTP_404_NOT_FOUND)

        try:
            start_time = float(request.data.get("start_time", 0.0))
            end_time = float(request.data.get("end_time", instance.duration))
        except (ValueError, TypeError):
            return Response({"error": "Thời gian start_time và end_time không hợp lệ!"}, status=status.HTTP_400_BAD_REQUEST)

        if start_time < 0:
            start_time = 0.0
        if end_time <= start_time:
            return Response({"error": "Thời gian kết thúc phải lớn hơn thời gian bắt đầu!"}, status=status.HTTP_400_BAD_REQUEST)

        replace_original = request.data.get("replace_original", True)

        src_path = instance.file.path
        dir_name = os.path.dirname(src_path)
        base_name = os.path.basename(src_path)
        tmp_trimmed = os.path.join(dir_name, f"trimmed_{int(time.time())}_{base_name}")

        duration = end_time - start_time
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(start_time),
            "-i", src_path,
            "-t", str(duration),
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
            "-c:a", "aac", "-b:a", "128k",
            tmp_trimmed
        ]
        try:
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        except Exception as e:
            return Response({"error": f"Lỗi FFmpeg khi cắt video cook: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        if not os.path.exists(tmp_trimmed) or os.path.getsize(tmp_trimmed) == 0:
            return Response({"error": "Không tạo được file video sau khi cắt!"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        new_duration = get_duration(tmp_trimmed)

        if replace_original:
            # Cắt là bỏ luôn: Ghi đè trực tiếp video thành phẩm cũ
            os.replace(tmp_trimmed, src_path)
            instance.duration = new_duration
            if not instance.title.startswith("[Đã cắt]"):
                instance.title = f"[Đã cắt] {instance.title}"
            instance.save(update_fields=["duration", "title", "updated_at"])
            ser = self.get_serializer(instance)
            return Response({
                "message": f"✂️ Đã cắt và bỏ luôn đoạn thừa của video cook thành công! Thời lượng mới: {new_duration:.1f}s.",
                "video": ser.data
            })
        else:
            # Cắt tạo thành 1 video cook mới trong kho
            rel_p = os.path.relpath(tmp_trimmed, settings.BASE_DIR / "media")
            new_v = VideoRendered.objects.create(
                campaign=instance.campaign,
                script=instance.script,
                title=f"[Đã cắt] {instance.title}",
                file=rel_p,
                duration=new_duration,
                slices_count=instance.slices_count,
                voice_used=instance.voice_used,
                caption=instance.caption,
                hashtags=instance.hashtags,
                is_published=False
            )
            ser = self.get_serializer(new_v)
            return Response({
                "message": f"✂️ Đã tạo video cook mới thành công! Thời lượng: {new_duration:.1f}s.",
                "video": ser.data
            })


class VideoJobViewSet(viewsets.ModelViewSet):
    """ViewSet theo dõi và quản lý hàng đợi công việc (Jobs Queue) chạy ngầm."""
    serializer_class = VideoJobSerializer

    def get_queryset(self):
        from django.utils import timezone
        from datetime import timedelta
        # Tự động phát hiện và đánh dấu FAILED các job bị treo (không cập nhật > 8 phút)
        stale_threshold = timezone.now() - timedelta(minutes=8)
        VideoJob.objects.filter(
            status__in=[VideoJob.Status.PENDING, VideoJob.Status.PROCESSING],
            updated_at__lt=stale_threshold
        ).update(
            status=VideoJob.Status.FAILED,
            progress_message="Tiến trình bị gián đoạn do hệ thống khởi động lại. Vui lòng bấm 'Thử Lại' để tiếp tục!"
        )
        return VideoJob.objects.all().order_by("-created_at")

    @action(detail=True, methods=["post"], url_path="retry")
    def retry(self, request, pk=None):
        job = self.get_object()
        job.status = VideoJob.Status.PENDING
        job.progress = 5
        job.progress_message = "Đang khởi động lại công việc trong hàng đợi..."
        job.error_message = ""
        job.save()

        if job.job_type == VideoJob.JobType.REMIX:
            job_executor.submit(execute_remix_job, str(job.id))
        elif job.job_type in [VideoJob.JobType.CRAWL_AUTO, VideoJob.JobType.CRAWL_COMPETITOR]:
            job_executor.submit(execute_crawl_job, str(job.id))
        elif job.job_type == VideoJob.JobType.BATCH_TIKTOK:
            job_executor.submit(execute_tiktok_download_and_remix_job, str(job.id))

        return Response({
            "message": f"Đã khởi động lại công việc '{job.title}'!",
            "job": VideoJobSerializer(job, context={"request": request}).data
        })

    @action(detail=True, methods=["post", "delete"], url_path="cancel")
    def cancel(self, request, pk=None):
        job = self.get_object()
        job.status = VideoJob.Status.FAILED
        job.progress_message = "Đã hủy bởi người dùng."
        job.save(update_fields=["status", "progress_message", "updated_at"])
        return Response({"message": f"Đã hủy công việc '{job.title}'!"})

    @action(detail=False, methods=["post"], url_path="clear-all")
    def clear_all(self, request):
        count = VideoJob.objects.count()
        VideoJob.objects.all().delete()
        return Response({"message": f"Đã dọn sạch toàn bộ {count} công việc trong hàng đợi!"})


class VideoFlowViewSet(viewsets.ModelViewSet):
    """ViewSet quản lý Quy trình tự động hóa (Flow Đi Ngủ)."""
    queryset = VideoFlow.objects.all()
    serializer_class = VideoFlowSerializer

    def perform_create(self, serializer):
        flow_obj = serializer.save()
        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        out_dir = str(settings.BASE_DIR / "media" / "outputs")
        inp_dir = str(settings.BASE_DIR / "media" / "inputs")
        video_ids = self.request.data.get("video_ids", [])

        t = threading.Thread(
            target=execute_sleep_flow,
            args=(flow_obj, api_key, out_dir, inp_dir, video_ids),
            daemon=True
        )
        t.start()


class BatchUploadVideoAPIView(APIView):
    """Tính năng 1: Up nhiều video trực tiếp từ máy/điện thoại."""
    def post(self, request):
        files = request.FILES.getlist("videos") or request.FILES.getlist("file")
        if not files:
            return Response({"error": "Vui lòng chọn ít nhất một file video!"}, status=status.HTTP_400_BAD_REQUEST)

        created_objs = []
        for f in files:
            v = VideoRaw.objects.create(
                title=f.name.rsplit(".", 1)[0],
                file=f
            )
            try:
                v.duration = get_duration(v.file.path)
                v.save(update_fields=["duration"])
            except Exception:
                pass
            created_objs.append(v)

        return Response(VideoRawSerializer(created_objs, many=True, context={"request": request}).data, status=status.HTTP_201_CREATED)


class BatchDownloadTikTokAPIView(APIView):
    """
    Tính năng 2: Nhập danh sách link TikTok:
    - Nếu auto_remix=True: Tải hàng loạt bóc logo -> Tự động cắt lát 4-7s -> Lồng giọng AI Trọng Trung 5 zem -> Cook video hoàn chỉnh (Chạy ngầm trong Queue).
    - Nếu auto_remix=False: Chỉ tải về bóc logo và nạp vào Kho video footage.
    """
    def post(self, request):
        urls = request.data.get("urls", [])
        if isinstance(urls, str):
            urls = [u.strip() for u in urls.splitlines() if u.strip().startswith("http")]

        if not urls:
            return Response({"error": "Vui lòng cung cấp danh sách link TikTok hợp lệ!"}, status=status.HTTP_400_BAD_REQUEST)

        auto_remix = request.data.get("auto_remix", False)

        # Chế độ 1-Click Pipeline: Tải về -> Tự trộn -> Ghép giọng -> Cook
        if auto_remix:
            topic = request.data.get("topic", "").strip()
            target_seconds = int(request.data.get("target_seconds", 40))
            voice = request.data.get("voice", "vi-VN-NamMinhNeural")

            title = f"Tải {len(urls)} link TikTok & Cắt Trộn Video ({target_seconds}s)"
            job = VideoJob.objects.create(
                job_type=VideoJob.JobType.BATCH_TIKTOK,
                title=title,
                status=VideoJob.Status.PENDING,
                progress=0,
                progress_message="Đã tiếp nhận yêu cầu tải & trộn video...",
                params={
                    "urls": urls,
                    "topic": topic,
                    "target_seconds": target_seconds,
                    "voice": voice
                }
            )

            job_executor.submit(execute_tiktok_download_and_remix_job, str(job.id))

            return Response({
                "message": f"Đã đưa yêu cầu 'Tải {len(urls)} clip TikTok & Tự Động Trộn Cook' vào hàng đợi chạy ngầm!",
                "job": VideoJobSerializer(job, context={"request": request}).data,
                "auto_remix": True
            }, status=status.HTTP_202_ACCEPTED)

        # Chế độ chỉ tải lưu vào kho
        inp_dir = str(settings.BASE_DIR / "media" / "inputs")
        downloaded_raws = []

        for u in urls:
            saved_file = download_tiktok_no_watermark(u, inp_dir, remove_outro=True)
            if saved_file and os.path.exists(saved_file):
                rel_path = os.path.relpath(saved_file, settings.BASE_DIR / "media")
                dur = get_duration(saved_file)
                v = VideoRaw.objects.create(
                    title=f"TikTok {os.path.basename(saved_file).rsplit('.', 1)[0]}",
                    file=rel_path,
                    duration=dur,
                    source_url=u
                )
                downloaded_raws.append(v)

        return Response({
            "message": f"Đã tải thành công {len(downloaded_raws)}/{len(urls)} video TikTok sạch logo vào kho!",
            "videos": VideoRawSerializer(downloaded_raws, many=True, context={"request": request}).data,
            "auto_remix": False
        }, status=status.HTTP_201_CREATED)


class CrawlVideoAPIView(APIView):
    """
    Tính năng 3: Crawl video với 2 Chế độ (Chạy ngầm trong Queue):
    - Chế độ 1: mode='auto' -> Cào theo từ khóa ngành hàng.
    - Chế độ 2: mode='competitor' -> Cào video từ kênh TikTok đối thủ (video nhà khác).
    """
    def post(self, request):
        mode = request.data.get("mode", "auto")
        count = int(request.data.get("count", 5))

        if mode == "competitor":
            channel_url = request.data.get("channel_url", "").strip()
            if not channel_url:
                channel_url = get_dynamic_constant("DEFAULT_COMPETITOR_CHANNEL", DEFAULT_COMPETITOR_CHANNEL)
            user_tag = channel_url.split("@")[-1].split("/")[0]
            title = f"Cào kênh đối thủ @{user_tag} ({count} clip)"
            job_type = VideoJob.JobType.CRAWL_COMPETITOR
            params = {"mode": "competitor", "channel_url": channel_url, "count": count}
        else:
            keyword = request.data.get("keyword", "bể bạt nuôi lươn").strip()
            title = f"Cào tự động ngành '{keyword}' ({count} clip)"
            job_type = VideoJob.JobType.CRAWL_AUTO
            params = {"mode": "auto", "keyword": keyword, "count": count}

        # Khởi tạo Job trong DB
        job = VideoJob.objects.create(
            job_type=job_type,
            title=title,
            status=VideoJob.Status.PENDING,
            progress=0,
            progress_message="Đã tiếp nhận yêu cầu cào video...",
            params=params
        )

        # Đẩy vào ThreadPool worker chạy nền
        job_executor.submit(execute_crawl_job, str(job.id))

        return Response({
            "message": f"Đã thêm công việc '{title}' vào hàng đợi chạy nền!",
            "job": VideoJobSerializer(job, context={"request": request}).data
        }, status=status.HTTP_202_ACCEPTED)


class RenderRemixVideoAPIView(APIView):
    """
    Cắt Lát & Trộn Video Lách Bản Quyền Chuẩn TikTok 9:16 (Chạy ngầm trong Queue):
    - Không chặn kết nối, cho phép tạo liên tiếp nhiều video.
    - Cắt lát 4.0 - 7.0s mượt mà, đè thương hiệu BỂ BẠT TRỌNG TRUNG & bạt 5 zem.
    """
    def post(self, request):
        topic = request.data.get("topic", "").strip()
        target_seconds = int(request.data.get("target_seconds", 40))
        voice = request.data.get("voice", "vi-VN-NamMinhNeural")
        video_ids = request.data.get("video_ids", [])

        # Kiểm tra kho video
        if video_ids:
            has_raw = VideoRaw.objects.filter(id__in=video_ids, is_active=True).exists()
        else:
            has_raw = VideoRaw.objects.filter(is_active=True).exists()

        if not has_raw:
            return Response({"error": "Không có video clip nào trong kho để cắt ghép! Hãy up video hoặc cào clip trước nhé."}, status=status.HTTP_400_BAD_REQUEST)

        title_display = f"Tạo video: {topic[:45]}" if topic else f"Tạo video Trọng Trung 5 Zem ({target_seconds}s)"

        # Tạo Job trong Queue
        job = VideoJob.objects.create(
            job_type=VideoJob.JobType.REMIX,
            title=title_display,
            status=VideoJob.Status.PENDING,
            progress=0,
            progress_message="Đã đưa vào hàng đợi...",
            params={
                "topic": topic,
                "target_seconds": target_seconds,
                "voice": voice,
                "video_ids": video_ids
            }
        )

        # Đẩy vào thread pool chạy nền
        job_executor.submit(execute_remix_job, str(job.id))

        return Response({
            "message": "Đã tiếp nhận yêu cầu sản xuất video vào hàng đợi! Hệ thống đang xử lý ngầm, bạn có thể tạo tiếp các video khác.",
            "job": VideoJobSerializer(job, context={"request": request}).data
        }, status=status.HTTP_202_ACCEPTED)


class ContentPillarsAPIView(APIView):
    """Lấy danh sách 10 trụ cột nội dung thực chiến và các chủ đề mẫu."""
    def get(self, request):
        pillars_list = []
        for key, p in CONTENT_PILLARS.items():
            pillars_list.append({
                "key": key,
                "title": p["title"],
                "desc": p["desc"],
                "icon": p.get("icon", "💡"),
                "topics": p["topics"],
                "count": len(p["topics"])
            })
        return Response({
            "total_pillars": len(pillars_list),
            "pillars": pillars_list,
            "total_preset_topics": len(get_all_preset_topics())
        })


class GenerateIdeasAPIView(APIView):
    """Cỗ máy sinh hàng loạt ý tưởng video ngắn mới lạ bằng AI (Gemini)."""
    def post(self, request):
        pillar_key = request.data.get("pillar", "").strip() or None
        count = int(request.data.get("count", 10))
        keyword = request.data.get("keyword", "").strip() or None

        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        ideas = generate_unlimited_content_ideas(
            api_key=api_key,
            pillar_key=pillar_key,
            count=count,
            custom_keyword=keyword
        )

        return Response({
            "pillar": pillar_key,
            "count": len(ideas),
            "ideas": ideas
        })


class GenerateScriptAPIView(APIView):
    """Sinh kịch bản Voiceover chi tiết + Hook Title và tùy chọn lưu vào kho kịch bản."""
    def post(self, request):
        topic = request.data.get("topic", "").strip()
        if not topic:
            return Response({"error": "Vui lòng cung cấp chủ đề video!"}, status=status.HTTP_400_BAD_REQUEST)

        target_seconds = int(request.data.get("target_seconds", 40))
        save_to_db = request.data.get("save_to_db", True)

        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        hook_title, script_text, word_count = generate_full_script_with_hook(
            api_key=api_key,
            topic=topic,
            target_seconds=target_seconds
        )

        script_obj_id = None
        if save_to_db:
            script_obj = VideoScript.objects.create(
                topic=topic,
                target_duration=target_seconds,
                target_words=word_count,
                content=script_text,
                model_used="gemini-content-engine"
            )
            script_obj_id = str(script_obj.id)

        return Response({
            "topic": topic,
            "hook_title": hook_title,
            "script": script_text,
            "word_count": word_count,
            "target_seconds": target_seconds,
            "script_id": script_obj_id
        }, status=status.HTTP_201_CREATED if save_to_db else status.HTTP_200_OK)



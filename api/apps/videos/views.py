import os
import time
import json
import uuid
import threading
import subprocess
from django.conf import settings
from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.decorators import action

from .models import VideoRaw, VideoScript, VideoCampaign, VideoRendered, VideoFlow, VideoJob
from .serializers import (
    VideoRawSerializer, VideoScriptSerializer, VideoCampaignSerializer,
    VideoRenderedSerializer, VideoFlowSerializer, VideoJobSerializer
)
from .services import (
    generate_gemini_script_with_brand, generate_tts_audio, generate_tts_audio_with_alignment,
    remix_videos_to_tiktok_format, get_duration, ascii_filename,
    get_daily_output_dir, get_daily_input_dir,
    download_tiktok_no_watermark, crawl_niche_videos, execute_sleep_flow,
    crawl_competitor_channel, job_executor, execute_remix_job, execute_crawl_job,
    execute_tiktok_download_and_remix_job
)
from .scene_inspector import (
    analyze_raw_video, batch_analyze_raw_videos,
    detect_video_has_text, clean_video_remove_text, batch_clean_videos_remove_text,
    split_video_into_3_baskets, quick_distribute_videos_to_3_baskets
)
from .content_engine import (
    get_all_preset_topics, get_pillars_for_profile,
    generate_unlimited_content_ideas, generate_full_script_with_hook
)
from apps.core.ai_client import get_ffmpeg_bin
from apps.core.models import get_dynamic_constant, get_request_profile, get_active_profile
from apps.core.constants import DEFAULT_COMPETITOR_CHANNEL

class VideoRawViewSet(viewsets.ModelViewSet):
    """Kho video clip thô được cô lập 100% theo từng Shop / Môi trường."""
    serializer_class = VideoRawSerializer

    def get_queryset(self):
        from apps.core.models import get_request_profile
        profile = get_request_profile(self.request)
        if profile and profile.is_default_template:
            qs = VideoRaw.objects.filter(Q(profile=profile) | Q(profile__isnull=True), is_active=True).order_by("-created_at")
        else:
            qs = VideoRaw.objects.filter(profile=profile, is_active=True).order_by("-created_at")
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(source_url__icontains=search) | Q(srt_transcript__icontains=search))
        line_id = self.request.query_params.get("line", "").strip()
        if line_id:
            qs = qs.filter(line_id=line_id)
        basket_type = self.request.query_params.get("basket_type", "").strip().upper()
        if basket_type in ("HOOK", "EXPERIENCE", "DETAIL", "GENERAL"):
            qs = qs.filter(basket_type=basket_type)
        return qs

    def perform_create(self, serializer):
        from apps.core.models import get_request_profile
        profile = get_request_profile(self.request)
        instance = serializer.save(profile=profile)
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
        from apps.core.models import get_request_profile
        profile = get_request_profile(request)
        if profile and profile.is_default_template:
            base_qs = VideoRaw.objects.filter(Q(profile=profile) | Q(profile__isnull=True), is_active=True)
        else:
            base_qs = VideoRaw.objects.filter(profile=profile, is_active=True)
        total = base_qs.count()
        hook_count = base_qs.filter(basket_type="HOOK").count()
        experience_count = base_qs.filter(basket_type="EXPERIENCE").count()
        detail_count = base_qs.filter(basket_type="DETAIL").count()
        general_count = base_qs.filter(basket_type="GENERAL").count()
        long_videos_count = base_qs.filter(duration__gt=4.5).count()
        has_text_count = base_qs.filter(scene_metadata__text_detection__has_text=True).count()
        clean_text_count = base_qs.filter(scene_metadata__text_detection__has_text=False).count()
        unscanned_text_count = max(0, total - has_text_count - clean_text_count)
        return Response({
            "total": total,
            "hook_count": hook_count,
            "experience_count": experience_count,
            "detail_count": detail_count,
            "general_count": general_count,
            "long_videos_count": long_videos_count,
            "has_text_count": has_text_count,
            "clean_text_count": clean_text_count,
            "unscanned_text_count": unscanned_text_count,
        })

    @action(detail=True, methods=["post"], url_path="change-basket")
    def change_basket(self, request, pk=None):
        """Đổi rổ cấu trúc cho 1 clip (HOOK, EXPERIENCE, DETAIL, GENERAL)."""
        instance = self.get_object()
        new_basket = request.data.get("basket_type", "HOOK").strip().upper()
        if new_basket not in ("HOOK", "EXPERIENCE", "DETAIL", "GENERAL"):
            return Response({"error": "Rổ không hợp lệ!"}, status=status.HTTP_400_BAD_REQUEST)
        instance.basket_type = new_basket
        instance.save(update_fields=["basket_type", "updated_at"])
        ser = self.get_serializer(instance)
        return Response({
            "message": f"✅ Đã chuyển clip sang rổ '{instance.get_basket_type_display()}'!",
            "video": ser.data
        })

    @action(detail=False, methods=["post"], url_path="auto-split-3-baskets")
    def auto_split_3_baskets(self, request):
        """
        Quét SRT + Gọt 3-4s & Lọc Vô Nghĩa (AI) vào 3 Rổ (Hook • Trải nghiệm • Chi tiết).
        Cắt các video dài nguyên bản thành các clip ngắn 3-4s và tự động phân bổ vào 3 rổ.
        """
        profile = get_request_profile(request)
        video_ids = request.data.get("ids", [])
        max_clip_dur = float(request.data.get("max_clip_dur", 3.8))
        delete_original = bool(request.data.get("delete_original", True))

        if profile and profile.is_default_template:
            qs = VideoRaw.objects.filter(Q(profile=profile) | Q(profile__isnull=True), is_active=True)
        else:
            qs = VideoRaw.objects.filter(profile=profile, is_active=True)

        if video_ids:
            qs = qs.filter(id__in=video_ids)

        target_videos = list(qs.order_by("-created_at")[:30])
        if not target_videos:
            return Response({"error": "Không có video nào trong kho để cắt 3-4s!"}, status=status.HTTP_400_BAD_REQUEST)

        total_created = 0
        split_sources = 0
        for v in target_videos:
            clips = split_video_into_3_baskets(
                v,
                max_clip_dur=max_clip_dur,
                delete_original=delete_original,
                max_clips_per_video=5
            )
            if clips:
                total_created += len(clips)
                split_sources += 1

        return Response({
            "message": f"🔥 Đã gọt 3-4s & phân vào 3 Rổ (Hook • Trải nghiệm • Chi tiết) thành công! Từ {split_sources} video tạo ra {total_created} clips chuẩn.",
            "split_sources": split_sources,
            "total_clips_created": total_created,
        })

    @action(detail=False, methods=["post"], url_path="quick-distribute-3-baskets")
    def quick_distribute_3_baskets(self, request):
        """Chia nhanh toàn bộ nguyên liệu hiện có vào 3 Rổ (Hook • Trải nghiệm • Chi tiết)."""
        profile = get_request_profile(request)
        ids = request.data.get("ids", None)
        res = quick_distribute_videos_to_3_baskets(profile=profile, video_ids=ids)
        return Response({
            "message": f"⚡ Đã chia nhanh {res['total']} clips vào 3 Rổ: 🔥 Hook ({res['hook_count']}) • ✨ Trải nghiệm ({res['experience_count']}) • 🔍 Chi tiết ({res['detail_count']})!",
            "stats": res
        })

    @action(detail=False, methods=["post"], url_path="merge-to-1-basket")
    def merge_to_1_basket(self, request):
        """Gom toàn bộ clip về 1 Rổ chung (GENERAL)."""
        profile = get_request_profile(request)
        if profile and profile.is_default_template:
            qs = VideoRaw.objects.filter(Q(profile=profile) | Q(profile__isnull=True), is_active=True)
        else:
            qs = VideoRaw.objects.filter(profile=profile, is_active=True)
        updated = qs.update(basket_type="GENERAL")
        return Response({
            "message": f"📦 Đã gom {updated} clips về chung 1 Rổ (Xào nhanh)!",
            "updated": updated
        })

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
            get_ffmpeg_bin(), "-y",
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

    @action(detail=True, methods=["post"], url_path="inspect")
    def inspect(self, request, pk=None):
        """
        AI 'xem' và phân tích sâu các phân cảnh trong clip footage:
        - Trích xuất các phân đoạn đắt giá (Highlight / Hook 3s đầu).
        - Gán nhãn ngữ nghĩa (xả đáy, bạt 5 zem, nuôi cá/lươn, cho ăn...).
        - Chấm điểm visual_score (1-10) và phát hiện cảnh rác (junk).
        """
        instance = self.get_object()
        force = request.data.get("force", True)
        ok = analyze_raw_video(instance, force=force)
        instance.refresh_from_db()
        ser = self.get_serializer(instance)
        if ok:
            return Response({
                "message": f"🌟 AI Gemini đã 'xem' và phân tích xong clip! Điểm chất lượng: {instance.quality_score}/10.",
                "video": ser.data
            })
        return Response({
            "message": "⚠️ Quá trình phân tích AI gặp sự cố, đã áp dụng phân đoạn an toàn dự phòng.",
            "video": ser.data
        }, status=status.HTTP_200_OK)

    @action(detail=False, methods=["post"], url_path="batch-inspect")
    def batch_inspect(self, request):
        """
        Quét và chạy phân tích AI hàng loạt cho các video chưa có metadata trong kho.
        Tự động bỏ qua các video đã COMPLETED.
        """
        limit = int(request.data.get("limit", 15))
        force = bool(request.data.get("force", False))
        video_ids = request.data.get("ids", None)
        profile = get_request_profile(request)

        qs = VideoRaw.objects.filter(is_active=True)
        if profile:
            qs = qs.filter(profile=profile)
        if video_ids and len(video_ids) > 0:
            qs = qs.filter(id__in=video_ids)
        if not force:
            qs = qs.filter(analyzed_status__in=["PENDING", "FAILED"])

        pending_count = qs.count()
        if pending_count == 0:
            return Response({
                "message": "🎉 Toàn bộ video đã chọn đều đã được AI soi cảnh hoàn tất! Không có video mới cần quét.",
                "pending_count": 0,
                "limit": limit
            }, status=status.HTTP_200_OK)

        # Chạy ngầm trong ThreadPool để không block request
        threading.Thread(target=batch_analyze_raw_videos, args=(limit, force, video_ids), daemon=True).start()

        return Response({
            "message": f"🚀 Đã kích hoạt tiến trình AI Soi Cảnh cho {min(pending_count, limit)} clip chưa xử lý (chạy ngầm)!",
            "pending_count": pending_count,
            "limit": limit
        }, status=status.HTTP_202_ACCEPTED)

    @action(detail=False, methods=["get"], url_path="inspection-stats")
    def inspection_stats(self, request):
        """Thống kê trạng thái phân tích AI của kho video footage."""
        from django.db.models import Avg
        total = VideoRaw.objects.filter(is_active=True).count()
        completed = VideoRaw.objects.filter(is_active=True, analyzed_status="COMPLETED").count()
        pending = VideoRaw.objects.filter(is_active=True, analyzed_status="PENDING").count()
        failed = VideoRaw.objects.filter(is_active=True, analyzed_status="FAILED").count()
        avg_score = VideoRaw.objects.filter(is_active=True, analyzed_status="COMPLETED").aggregate(Avg("quality_score"))["quality_score__avg"] or 0.0

        return Response({
            "total": total,
            "completed": completed,
            "pending": pending,
            "failed": failed,
            "avg_quality_score": round(avg_score, 1)
        })

    @action(detail=True, methods=["post"], url_path="clean-text")
    def clean_text(self, request, pk=None):
        """
        AI Quét và loại bỏ phân đoạn có chữ/watermark/SĐT:
        - dry_run = True: Chỉ quét đưa ra gợi ý phân đoạn cắt (preview_start, preview_end, detected_text)
        - dry_run = False: Thực sự cắt bằng FFmpeg (sau khi user bấm Xác nhận)
        - clean_intervals: Mốc cắt người dùng đã xác nhận hoặc tinh chỉnh
        """
        instance = self.get_object()
        dry_run = bool(request.data.get("dry_run", False))
        clean_intervals = request.data.get("clean_intervals", None)

        res = clean_video_remove_text(instance, dry_run=dry_run, clean_intervals=clean_intervals)
        instance.refresh_from_db()
        ser = self.get_serializer(instance)
        return Response({
            "result": res,
            "video": ser.data
        }, status=status.HTTP_200_OK if res.get("status") != "error" else status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["post"], url_path="batch-clean-text")
    def batch_clean_text(self, request):
        """
        Quét và loại bỏ các đoạn có chữ hàng loạt:
        - dry_run = True: AI quét trước, đưa ra danh sách đề xuất cắt cho từng clip (Chờ xác nhận)
        - confirmed_items: Danh sách các clip user đã bấm Xác Nhận Cắt
        """
        ids = request.data.get("ids", [])
        limit = int(request.data.get("limit", 15))
        dry_run = bool(request.data.get("dry_run", False))
        confirmed_items = request.data.get("confirmed_items", None)
        force = bool(request.data.get("force", False))
        profile = get_request_profile(request)

        res = batch_clean_videos_remove_text(
            video_ids=ids,
            limit=limit,
            profile=profile,
            dry_run=dry_run,
            confirmed_items=confirmed_items,
            force=force
        )
        return Response(res, status=status.HTTP_200_OK)

    @action(detail=False, methods=["post"], url_path="scan-text")
    def scan_text(self, request):
        """Quét nhận diện dính chữ / logo / phụ đề cũ bằng AI hàng loạt cho các clip 3-4s."""
        from concurrent.futures import ThreadPoolExecutor, as_completed

        limit = int(request.data.get("limit", 300))
        force = bool(request.data.get("force", False))
        ids = request.data.get("ids", [])
        profile = get_request_profile(request)

        if profile and profile.is_default_template:
            qs = VideoRaw.objects.filter(Q(profile=profile) | Q(profile__isnull=True), is_active=True)
        elif profile:
            qs = VideoRaw.objects.filter(profile=profile, is_active=True)
        else:
            qs = VideoRaw.objects.filter(is_active=True)

        if ids:
            qs = qs.filter(id__in=ids)
        elif not force:
            qs = qs.filter(scene_metadata__text_detection__isnull=True)

        videos = list(qs.order_by("-created_at")[:limit])
        results = []
        has_text_found = 0
        clean_found = 0

        def _scan_one(v_obj):
            r = detect_video_has_text(v_obj, force=force)
            return {"id": str(v_obj.id), "title": v_obj.title, "text_detection": r}

        if videos:
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = [executor.submit(_scan_one, v) for v in videos]
                for fut in as_completed(futures):
                    try:
                        item = fut.result()
                        results.append(item)
                        if item["text_detection"].get("has_text"):
                            has_text_found += 1
                        else:
                            clean_found += 1
                    except Exception as ex:
                        print(f"⚠️ Lỗi scan clip: {ex}")

        return Response({
            "scanned": len(results),
            "has_text_count": has_text_found,
            "clean_count": clean_found,
            "message": f"🔍 Đã quét xong {len(results)} clip 3–4s: Phát hiện ⚠️ {has_text_found} clip dính chữ/logo • ✅ {clean_found} clip sạch!",
            "results": results
        })

    @action(detail=True, methods=["post"], url_path="toggle-text-flag")
    def toggle_text_flag(self, request, pk=None):
        """Đánh dấu hoặc bỏ đánh dấu clip dính chữ thủ công để rà soát nhanh."""
        instance = self.get_object()
        meta = dict(instance.scene_metadata or {})
        cur_td = meta.get("text_detection") or {}
        if "has_text" in request.data:
            new_flag = bool(request.data.get("has_text"))
        else:
            new_flag = not bool(cur_td.get("has_text", False))

        meta["text_detection"] = {
            "has_text": new_flag,
            "confidence": 1.0,
            "detected_text": "Đánh dấu dính chữ" if new_flag else "",
            "details": "⚠️ Clip được đánh dấu dính chữ/logo cần xóa" if new_flag else "✅ Clip đã xác nhận sạch chữ",
            "checked_at": time.time(),
        }
        instance.scene_metadata = meta
        instance.save(update_fields=["scene_metadata", "updated_at"])
        ser = self.get_serializer(instance)
        return Response({
            "message": "⚠️ Đã gắn cảnh báo DÍNH CHỮ cho clip!" if new_flag else "✅ Đã xác nhận clip SẠCH CHỮ!",
            "video": ser.data,
        })

    @action(detail=False, methods=["post"], url_path="delete-text-videos")
    def delete_text_videos(self, request):
        """Xóa toàn bộ các clip đang bị cảnh báo dính chữ (has_text = True) trong kho."""
        profile = get_request_profile(request)
        ids = request.data.get("ids", [])

        if profile and profile.is_default_template:
            qs = VideoRaw.objects.filter(Q(profile=profile) | Q(profile__isnull=True), is_active=True)
        elif profile:
            qs = VideoRaw.objects.filter(profile=profile, is_active=True)
        else:
            qs = VideoRaw.objects.filter(is_active=True)

        if ids:
            qs = qs.filter(id__in=ids)
        else:
            qs = qs.filter(scene_metadata__text_detection__has_text=True)

        items = list(qs)
        if not items:
            return Response({"error": "Không có clip dính chữ nào để xóa!"}, status=status.HTTP_400_BAD_REQUEST)

        deleted_count = 0
        for item in items:
            try:
                if item.file and os.path.exists(item.file.path):
                    os.remove(item.file.path)
            except Exception:
                pass
            item.delete()
            deleted_count += 1

        return Response({
            "deleted_count": deleted_count,
            "message": f"🗑️ Đã xóa sạch {deleted_count} clip dính chữ/logo khỏi kho!"
        })


class VideoScriptViewSet(viewsets.ModelViewSet):
    """Kho kịch bản video AI được cô lập 100% theo từng Shop / Môi trường."""
    serializer_class = VideoScriptSerializer

    def get_queryset(self):
        from apps.core.models import get_request_profile
        profile = get_request_profile(self.request)
        return VideoScript.objects.filter(profile=profile).order_by("-created_at")

    def perform_create(self, serializer):
        from apps.core.models import get_request_profile
        profile = get_request_profile(self.request)
        serializer.save(profile=profile)


class VideoCampaignViewSet(viewsets.ModelViewSet):
    queryset = VideoCampaign.objects.all()
    serializer_class = VideoCampaignSerializer


class VideoRenderedViewSet(viewsets.ModelViewSet):
    """Kho video thành phẩm đã render được cô lập 100% theo từng Shop / Môi trường."""
    serializer_class = VideoRenderedSerializer

    def get_queryset(self):
        from apps.core.models import get_request_profile
        profile = get_request_profile(self.request)
        if profile and profile.is_default_template:
            qs = VideoRendered.objects.filter(Q(profile=profile) | Q(profile__isnull=True)).order_by("-created_at")
        else:
            qs = VideoRendered.objects.filter(profile=profile).order_by("-created_at")
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(caption__icontains=search))
        line_id = self.request.query_params.get("line", "").strip()
        if line_id:
            qs = qs.filter(line_id=line_id)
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
        from apps.core.models import get_request_profile
        profile = get_request_profile(request)
        if profile and profile.is_default_template:
            base_qs = VideoRendered.objects.filter(Q(profile=profile) | Q(profile__isnull=True))
        else:
            base_qs = VideoRendered.objects.filter(profile=profile)
        total = base_qs.count()
        published = base_qs.filter(is_published=True).count()
        unpublished = total - published
        return Response({
            "total": total,
            "published": published,
            "unpublished": unpublished
        })

    @action(detail=True, methods=["post"], url_path="generate-cover")
    def generate_cover(self, request, pk=None):
        """Tạo (hoặc tạo lại) ảnh bìa 9:16 từ khung hình thật đẹp nhất của video theo mẫu thương hiệu của shop."""
        from .cover import generate_cover_for_rendered
        video = self.get_object()
        rel = generate_cover_for_rendered(video, hook_text=(request.data.get("hook_text") or "").strip())
        if not rel:
            return Response({"error": "Không tạo được ảnh bìa (không đọc được video hoặc không chọn được khung hình)."},
                            status=status.HTTP_400_BAD_REQUEST)
        video.refresh_from_db()
        return Response({"message": "Đã tạo ảnh bìa từ khung hình đẹp nhất.", "cover_url": request.build_absolute_uri(video.cover_image.url)})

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
                if item.audio_file and os.path.exists(item.audio_file.path):
                    os.remove(item.audio_file.path)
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
            get_ffmpeg_bin(), "-y",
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

    @action(detail=True, methods=["post"], url_path="revoice")
    def revoice(self, request, pk=None):
        """
        Lồng tiếng / Gen lại giọng đọc cho video thành phẩm:
        Hỗ trợ 2 MODE:
        - Mode 1 (ai_generated): AI tự sinh kịch bản theo topic/tiêu đề rồi tự đọc ghép vào video.
        - Mode 2 (custom_script): Đưa kịch bản sẵn của người dùng -> AI chuyển thành giọng rồi gắn vào video.
        """
        instance = self.get_object()
        if not instance.file or not os.path.exists(instance.file.path):
            return Response({"error": "File video không tồn tại trên hệ thống!"}, status=status.HTTP_404_NOT_FOUND)

        mode = request.data.get("mode", "custom_script")  # 'ai_generated' hoặc 'custom_script'
        voice = request.data.get("voice", instance.voice_used or "vi-VN-NamMinhNeural").strip()
        replace_original = request.data.get("replace_original", True)
        new_title = request.data.get("title", "").strip() or instance.title
        script_text = request.data.get("script_text", "").strip()
        topic = request.data.get("topic", "").strip()

        from apps.videos.services import revoice_single_video
        from apps.videos.content_engine import generate_full_script_with_hook, remove_animal_icons

        from apps.core.models import get_request_profile
        profile = get_request_profile(request)

        if mode == "ai_generated":
            # Mode 1: AI tự sinh text
            api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
            target_topic = topic or re.sub(r"^\[.*?\]\s*", "", instance.title).strip()
            target_duration = int(instance.duration) if instance.duration > 10 else 40
            try:
                hook, script_text, _ = generate_full_script_with_hook(
                    api_key=api_key,
                    topic=target_topic,
                    target_seconds=target_duration
                )
                if not new_title:
                    new_title = f"[{profile.name}] {remove_animal_icons(hook)}"
            except Exception:
                if not script_text:
                    script_text = instance.script.content if (instance.script and instance.script.content) else instance.title
        else:
            # Mode 2: Đưa kịch bản sẵn
            if not script_text:
                if instance.script and instance.script.content:
                    script_text = instance.script.content
                elif instance.caption:
                    script_text = instance.caption.split("📞")[0].split("🛒")[0].strip()
                else:
                    script_text = instance.title

        script_text = remove_animal_icons(script_text)

        ok, msg, res_obj = revoice_single_video(
            video_rendered=instance,
            text=script_text,
            voice=voice,
            replace_original=replace_original,
            new_title=remove_animal_icons(new_title)
        )

        if not ok:
            return Response({"error": msg}, status=status.HTTP_400_BAD_REQUEST)

        ser = self.get_serializer(res_obj)
        return Response({
            "message": f"🎙️ {msg}",
            "mode": mode,
            "script_used": script_text,
            "video": ser.data
        })

    @action(detail=False, methods=["post"], url_path="bulk-revoice")
    def bulk_revoice(self, request):
        """
        Lồng tiếng hàng loạt cho các video đã chọn với 2 mode:
        - ids: danh sách ID video thành phẩm
        - mode: 'ai_generated' hoặc 'custom_script'
        - voice: giọng đọc
        - script_text: kịch bản dùng chung nếu mode='custom_script' (nếu để trống dùng kịch bản riêng của từng video)
        """
        ids = request.data.get("ids", [])
        if not ids:
            return Response({"error": "Vui lòng chọn ít nhất một video!"}, status=status.HTTP_400_BAD_REQUEST)

        mode = request.data.get("mode", "custom_script")
        voice = request.data.get("voice", "vi-VN-NamMinhNeural").strip()
        common_script = request.data.get("script_text", "").strip()

        from apps.videos.services import revoice_single_video
        from apps.videos.content_engine import generate_full_script_with_hook, remove_animal_icons

        success_count = 0
        failed_count = 0
        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")

        for vid in VideoRendered.objects.filter(id__in=ids):
            if mode == "ai_generated":
                target_topic = re.sub(r"^\[.*?\]\s*", "", vid.title).strip()
                try:
                    _, text, _ = generate_full_script_with_hook(
                        api_key=api_key,
                        topic=target_topic,
                        target_seconds=int(vid.duration) if vid.duration > 10 else 40
                    )
                except Exception:
                    text = vid.script.content if (vid.script and vid.script.content) else vid.title
            else:
                if common_script:
                    text = common_script
                elif vid.script and vid.script.content:
                    text = vid.script.content
                else:
                    text = vid.title

            text = remove_animal_icons(text)
            ok, _, _ = revoice_single_video(
                video_rendered=vid,
                text=text,
                voice=voice,
                replace_original=True,
                new_title=remove_animal_icons(vid.title)
            )
            if ok:
                success_count += 1
            else:
                failed_count += 1

        return Response({
            "message": f"🎙️ Đã lồng tiếng thành công {success_count} video!" + (f" (Lỗi: {failed_count})" if failed_count > 0 else ""),
            "success_count": success_count,
            "failed_count": failed_count
        })


class VideoJobViewSet(viewsets.ModelViewSet):
    """ViewSet theo dõi và quản lý hàng đợi công việc (Jobs Queue) được cô lập theo từng Shop / Môi trường."""
    serializer_class = VideoJobSerializer

    def get_queryset(self):
        from apps.core.models import get_request_profile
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
        profile = get_request_profile(self.request)
        return VideoJob.objects.filter(profile=profile).order_by("-created_at")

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
        from apps.core.models import get_request_profile
        profile = get_request_profile(request)
        count = VideoJob.objects.filter(profile=profile).count()
        VideoJob.objects.filter(profile=profile).delete()
        return Response({"message": f"Đã dọn sạch toàn bộ {count} công việc trong hàng đợi của shop!"})


class VideoFlowViewSet(viewsets.ModelViewSet):
    """ViewSet quản lý Quy trình tự động hóa (Flow Đi Ngủ) được cô lập theo từng Shop / Môi trường."""
    serializer_class = VideoFlowSerializer

    def get_queryset(self):
        from apps.core.models import get_request_profile
        profile = get_request_profile(self.request)
        return VideoFlow.objects.filter(profile=profile).order_by("-created_at")

    def perform_create(self, serializer):
        from apps.core.models import get_request_profile
        profile = get_request_profile(self.request)
        flow_obj = serializer.save(profile=profile)
        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        out_dir = get_daily_output_dir(profile)[0]
        inp_dir = get_daily_input_dir(profile)[0]
        video_ids = self.request.data.get("video_ids", [])

        t = threading.Thread(
            target=execute_sleep_flow,
            args=(flow_obj, api_key, out_dir, inp_dir, video_ids),
            daemon=True
        )
        t.start()

    @action(detail=True, methods=["post"], url_path="resume")
    def resume_flow(self, request, pk=None):
        """Tiếp tục chạy flow bị gián đoạn (ví dụ sau restart server)."""
        flow_obj = self.get_object()
        if flow_obj.created_videos_count >= flow_obj.video_count:
            return Response({"error": "Flow này đã tạo đủ số lượng video thành phẩm!"}, status=status.HTTP_400_BAD_REQUEST)

        flow_obj.status = VideoFlow.FlowStatus.RENDERING
        flow_obj.log += f"\n🔄 TIẾP TỤC SẢN XUẤT: Kích hoạt chạy tiếp từ video #{flow_obj.created_videos_count + 1}/{flow_obj.video_count}...\n"
        flow_obj.save(update_fields=["status", "log"])

        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        out_dir = get_daily_output_dir(flow_obj.profile)[0]
        inp_dir = get_daily_input_dir(flow_obj.profile)[0]

        t = threading.Thread(
            target=execute_sleep_flow,
            args=(flow_obj, api_key, out_dir, inp_dir, []),
            daemon=True
        )
        t.start()
        return Response({"message": f"🚀 Đã kích hoạt chạy tiếp Flow từ video #{flow_obj.created_videos_count + 1}!"})

    @action(detail=True, methods=["post"], url_path="stop")
    def stop_flow(self, request, pk=None):
        """Dừng flow đang chạy hoặc đang kẹt, chốt kết quả hiện tại."""
        flow_obj = self.get_object()
        flow_obj.status = VideoFlow.FlowStatus.COMPLETED
        flow_obj.log += f"\n⏹️ ĐÃ DỪNG: Người dùng chủ động chốt dừng Flow. Đã hoàn thành {flow_obj.created_videos_count}/{flow_obj.video_count} video.\n"
        flow_obj.save(update_fields=["status", "log"])
        return Response({"message": f"✅ Đã dừng Flow thành công! Đã chốt {flow_obj.created_videos_count} video thành phẩm."})


class BatchUploadVideoAPIView(APIView):
    """
    Tính năng 1: Up nhiều video trực tiếp từ máy/điện thoại.
    - Nhận file và LƯU NGAY (trả về trong vài giây, không chờ ffmpeg).
    - Đo thời lượng và cắt AI thành clip 3-4s chia vào 3 Rổ (Hook • Trải nghiệm • Chi tiết) chạy NỀN.
    - Hoặc upload trực tiếp vào 1 Rổ chỉ định (HOOK, EXPERIENCE, DETAIL, GENERAL).
    """
    def post(self, request):
        files = request.FILES.getlist("videos") or request.FILES.getlist("file")
        if not files:
            return Response({"error": "Vui lòng chọn ít nhất một file video!"}, status=status.HTTP_400_BAD_REQUEST)

        from apps.core.models import get_request_profile
        profile = get_request_profile(request)

        target_basket = request.data.get("basket_type", "").strip().upper()
        auto_split = str(request.data.get("auto_split_3_baskets", "true")).lower() in ("true", "1", "yes")
        basket = target_basket if target_basket in ("HOOK", "EXPERIENCE", "DETAIL", "GENERAL") else "GENERAL"

        saved = []
        for f in files:
            original_title = f.name.rsplit(".", 1)[0]
            f.name = ascii_filename(f.name)  # tên file lưu trên đĩa: ASCII để ffmpeg không lỗi với chữ có dấu
            v = VideoRaw.objects.create(profile=profile, title=original_title, file=f, basket_type=basket)
            saved.append(v.id)

        # Đo thời lượng + cắt clip ở nền, không giữ request của người dùng
        job_executor.submit(_process_uploaded_raws, [str(i) for i in saved], target_basket if target_basket in ("HOOK", "EXPERIENCE", "DETAIL") else None, auto_split)

        return Response({
            "message": f"Đã nhận {len(saved)} video. Đang cắt clip ở nền, danh sách sẽ tự cập nhật.",
            "queued": len(saved),
            "ids": [str(i) for i in saved],
        }, status=status.HTTP_202_ACCEPTED)


def _process_uploaded_raws(raw_ids, target_basket, auto_split):
    """Chạy nền: đo thời lượng và (nếu bật) cắt 3 rổ cho từng video vừa nạp."""
    for rid in raw_ids:
        try:
            v = VideoRaw.objects.get(id=rid)
        except VideoRaw.DoesNotExist:
            continue
        try:
            v.duration = get_duration(v.file.path)
            v.save(update_fields=["duration"])
        except Exception as e:
            print(f"⚠️ Không đọc được thời lượng {rid}: {e}")
            continue
        try:
            if auto_split and v.duration > 4.2:
                clips = split_video_into_3_baskets(v, max_clip_dur=3.8, delete_original=True, max_clips_per_video=6)
                if clips and target_basket:
                    for c in clips:
                        c.basket_type = target_basket
                        c.save(update_fields=["basket_type"])
            elif auto_split:
                split_video_into_3_baskets(v, max_clip_dur=3.8, delete_original=False)
            elif target_basket:
                v.basket_type = target_basket
                v.save(update_fields=["basket_type"])
        except Exception as e:
            print(f"⚠️ Lỗi cắt clip {rid}: {e}")


class BatchDownloadTikTokAPIView(APIView):
    """
    Tính năng 2: Nhập danh sách link TikTok:
    - Nếu auto_remix=True: Tải hàng loạt bóc logo -> Tự động cắt lát -> Lồng giọng AI -> Cook video hoàn chỉnh.
    - Nếu auto_remix=False: Tải về bóc logo -> Mặc định tự động cắt 3-4s & chia vào 3 Rổ (Hook • Trải nghiệm • Chi tiết).
    """
    def post(self, request):
        urls = request.data.get("urls", [])
        if isinstance(urls, str):
            urls = [u.strip() for u in urls.splitlines() if u.strip().startswith("http")]

        if not urls:
            return Response({"error": "Vui lòng cung cấp danh sách link TikTok hợp lệ!"}, status=status.HTTP_400_BAD_REQUEST)

        auto_remix = request.data.get("auto_remix", False)
        auto_split_3_baskets = str(request.data.get("auto_split_3_baskets", "true")).lower() in ("true", "1", "yes")
        from apps.core.models import get_request_profile
        profile = get_request_profile(request)

        # Chế độ 1-Click Pipeline: Tải về -> Tự trộn -> Ghép giọng -> Cook
        if auto_remix:
            topic = request.data.get("topic", "").strip()
            target_seconds = int(request.data.get("target_seconds", 40))
            voice = request.data.get("voice", "vi-VN-NamMinhNeural")

            remix_mode = request.data.get("remix_mode", "ai")
            title = f"Tải {len(urls)} link TikTok & Cắt Trộn Video ({target_seconds}s)"
            job = VideoJob.objects.create(
                profile=profile,
                job_type=VideoJob.JobType.BATCH_TIKTOK,
                title=title,
                status=VideoJob.Status.PENDING,
                progress=0,
                progress_message="Đã tiếp nhận yêu cầu tải & trộn video...",
                params={
                    "urls": urls,
                    "topic": topic,
                    "target_seconds": target_seconds,
                    "voice": voice,
                    "remix_mode": remix_mode
                }
            )

            job_executor.submit(execute_tiktok_download_and_remix_job, str(job.id))

            return Response({
                "message": f"Đã đưa yêu cầu 'Tải {len(urls)} clip TikTok & Tự Động Trộn Cook' vào hàng đợi chạy ngầm!",
                "job": VideoJobSerializer(job, context={"request": request}).data,
                "auto_remix": True
            }, status=status.HTTP_202_ACCEPTED)

        # Chế độ tải lưu vào kho (Kèm tự động cắt 3-4s vào 3 Rổ nếu bật)
        inp_dir = get_daily_input_dir(profile)[0]
        downloaded_raws = []

        for u in urls:
            saved_file = download_tiktok_no_watermark(u, inp_dir, remove_outro=True)
            if saved_file and os.path.exists(saved_file):
                rel_path = os.path.relpath(saved_file, settings.BASE_DIR / "media")
                dur = get_duration(saved_file)
                v = VideoRaw.objects.create(
                    profile=profile,
                    title=f"TikTok {os.path.basename(saved_file).rsplit('.', 1)[0]}",
                    file=rel_path,
                    duration=dur,
                    source_url=u
                )
                if auto_split_3_baskets:
                    clips = split_video_into_3_baskets(v, max_clip_dur=3.8, delete_original=True, max_clips_per_video=6)
                    if clips:
                        downloaded_raws.extend(clips)
                    else:
                        downloaded_raws.append(v)
                else:
                    downloaded_raws.append(v)

        msg = (
            f"🔥 Đã tải & cắt AI thành {len(downloaded_raws)} clips (3-4s) phân vào 3 Rổ (Hook • Trải nghiệm • Chi tiết)!"
            if auto_split_3_baskets else
            f"Đã tải thành công {len(downloaded_raws)}/{len(urls)} video TikTok sạch logo vào kho!"
        )
        return Response({
            "message": msg,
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
        engine = request.data.get("engine", "browserskill")
        min_score = float(request.data.get("min_score", 45.0))

        from apps.core.models import get_request_profile
        profile = get_request_profile(request)

        if mode == "competitor":
            channel_url = request.data.get("channel_url", "").strip()
            if not channel_url:
                channel_url = get_dynamic_constant("DEFAULT_COMPETITOR_CHANNEL", DEFAULT_COMPETITOR_CHANNEL)
            user_tag = channel_url.split("@")[-1].split("/")[0]
            engine_tag = "BrowserSkill" if engine == "browserskill" else "Playwright"
            title = f"{engine_tag} cào kênh đối thủ @{user_tag} ({count} clip chuẩn)"
            job_type = VideoJob.JobType.CRAWL_COMPETITOR
            params = {
                "mode": "competitor",
                "channel_url": channel_url,
                "count": count,
                "engine": engine,
                "min_score": min_score,
                "profile_id": str(profile.id)
            }
        else:
            default_kw = f"{profile.name} {profile.niche}".strip()
            keyword = request.data.get("keyword", "").strip() or default_kw
            engine_tag = "BrowserSkill" if engine == "browserskill" else "Playwright"
            title = f"{engine_tag} cào tự động ngành '{keyword}' ({count} clip chuẩn)"
            job_type = VideoJob.JobType.CRAWL_AUTO
            params = {
                "mode": "auto",
                "keyword": keyword,
                "count": count,
                "engine": engine,
                "min_score": min_score,
                "profile_id": str(profile.id)
            }

        # Khởi tạo Job trong DB
        job = VideoJob.objects.create(
            profile=profile,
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
        custom_script = request.data.get("custom_script", "").strip() or request.data.get("script", "").strip()
        custom_audio = request.data.get("custom_audio", "").strip()
        speed = request.data.get("speed", 1.25)
        target_seconds = int(request.data.get("target_seconds", 40))
        voice = request.data.get("voice", "vi-VN-NamMinhNeural")
        video_ids = request.data.get("video_ids", [])
        remix_mode = request.data.get("remix_mode", "ai")
        avoid_text_raw = request.data.get("avoid_text", True)
        if isinstance(avoid_text_raw, str):
            avoid_text = avoid_text_raw.strip().lower() not in ["false", "0", "no", "off"]
        else:
            avoid_text = bool(avoid_text_raw)

        # Kiểm tra kho video
        if video_ids:
            has_raw = VideoRaw.objects.filter(id__in=video_ids, is_active=True).exists()
        else:
            has_raw = VideoRaw.objects.filter(is_active=True).exists()

        if not has_raw:
            return Response({"error": "Không có video clip nào trong kho để cắt ghép! Hãy up video hoặc cào clip trước nhé."}, status=status.HTTP_400_BAD_REQUEST)

        from apps.core.models import get_request_profile
        profile = get_request_profile(request)

        mode_badge = "🎲 Trộn" if str(remix_mode).lower() in ["shuffle", "random", "tron"] else "🌟 AI"
        audio_badge = "🎙️ Giọng thu âm" if custom_audio else ""
        prefix = f"[{mode_badge}{(' | ' + audio_badge) if audio_badge else ''}]"

        if custom_script:
            title_display = f"{prefix} Lời đọc: {custom_script[:35]}..."
        elif topic:
            title_display = f"{prefix} {topic[:40]}"
        elif custom_audio:
            title_display = f"{prefix} Ghép clip kho với file giọng đọc đã thu âm"
        else:
            title_display = f"{prefix} Video {profile.name} ({target_seconds}s)"

        slice_pacing = request.data.get("slice_pacing", "balanced")
        enable_hook = request.data.get("enable_hook", False)
        if isinstance(enable_hook, str):
            enable_hook = enable_hook.lower().strip() not in ["false", "0", "no", "off"]
        else:
            enable_hook = bool(enable_hook)

        hook_text = str(request.data.get("hook_text", "")).strip()
        hook_style = str(request.data.get("hook_style", "intro_3s")).strip()
        hook_color = str(request.data.get("hook_color", "yellow")).strip()
        try:
            hook_duration = float(request.data.get("hook_duration", 0.1))
        except (ValueError, TypeError):
            hook_duration = 0.1

        enable_cover = request.data.get("enable_cover", True)
        if isinstance(enable_cover, str):
            enable_cover = enable_cover.lower().strip() not in ["false", "0", "no", "off"]
        else:
            enable_cover = bool(enable_cover)

        enable_sub = request.data.get("enable_sub", True)
        if isinstance(enable_sub, str):
            enable_sub = enable_sub.lower().strip() not in ["false", "0", "no", "off"]
        else:
            enable_sub = bool(enable_sub)
        sub_style = str(request.data.get("sub_style", "box_yellow")).strip()

        # Tạo Job trong Queue
        job = VideoJob.objects.create(
            profile=profile,
            job_type=VideoJob.JobType.REMIX,
            title=title_display,
            status=VideoJob.Status.PENDING,
            progress=0,
            progress_message="Đã đưa vào hàng đợi...",
            params={
                "profile_id": str(profile.id),
                "topic": topic,
                "custom_script": custom_script,
                "custom_audio": custom_audio,
                "speed": speed,
                "target_seconds": target_seconds,
                "voice": voice,
                "video_ids": video_ids,
                "remix_mode": remix_mode,
                "avoid_text": avoid_text,
                "slice_pacing": slice_pacing,
                "enable_hook": enable_hook,
                "hook_text": hook_text,
                "hook_style": hook_style,
                "hook_color": hook_color,
                "hook_duration": hook_duration,
                "enable_sub": enable_sub,
                "enable_cover": enable_cover,
                "sub_style": sub_style
            }
        )

        # Đẩy vào thread pool chạy nền
        job_executor.submit(execute_remix_job, str(job.id))

        return Response({
            "message": "Đã tiếp nhận yêu cầu sản xuất video vào hàng đợi! Hệ thống đang xử lý ngầm, bạn có thể tạo tiếp các video khác.",
            "job": VideoJobSerializer(job, context={"request": request}).data
        }, status=status.HTTP_202_ACCEPTED)


class ContentPillarsAPIView(APIView):
    """Lấy danh sách trụ cột nội dung thực chiến và các chủ đề mẫu theo Profile của Shop."""
    def get(self, request):
        profile = get_request_profile(request)
        pillars_dict = get_pillars_for_profile(profile)
        pillars_list = []
        for key, p in pillars_dict.items():
            pillars_list.append({
                "key": key,
                "title": p.get("title", ""),
                "desc": p.get("desc", ""),
                "icon": p.get("icon", "💡"),
                "topics": p.get("topics", []),
                "count": len(p.get("topics", []))
            })
        all_topics = get_all_preset_topics(profile)
        return Response({
            "profile_id": str(profile.id) if profile else None,
            "profile_name": profile.name if profile else "Shop",
            "profile_niche": profile.niche if profile else "",
            "total_pillars": len(pillars_list),
            "pillars": pillars_list,
            "total_preset_topics": len(all_topics)
        })


class UpdateContentPillarsAPIView(APIView):
    """Cập nhật / Lưu cấu hình danh sách trụ cột nội dung của Shop."""
    def post(self, request):
        profile = get_request_profile(request)
        if not profile:
            return Response({"error": "Không tìm thấy hồ sơ Shop để cập nhật!"}, status=status.HTTP_404_NOT_FOUND)

        pillars = request.data.get("pillars", [])
        if not isinstance(pillars, list):
            return Response({"error": "Dữ liệu trụ cột pillars phải là danh sách (List)!"}, status=status.HTTP_400_BAD_REQUEST)

        # Chuẩn hóa cấu trúc
        cleaned_pillars = []
        for idx, p in enumerate(pillars):
            if not isinstance(p, dict):
                continue
            title = str(p.get("title", "")).strip()
            if not title:
                continue
            key = str(p.get("key", f"pillar_{idx+1}")).strip() or f"pillar_{idx+1}"
            icon = str(p.get("icon", "💡")).strip() or "💡"
            desc = str(p.get("desc", "")).strip()
            raw_topics = p.get("topics", [])
            topics = [str(t).strip() for t in raw_topics if str(t).strip()]
            cleaned_pillars.append({
                "key": key,
                "icon": icon,
                "title": title,
                "desc": desc,
                "topics": topics
            })

        profile.content_pillars = cleaned_pillars
        profile.save(update_fields=["content_pillars", "updated_at"])

        return Response({
            "message": f"✅ Đã lưu thành công {len(cleaned_pillars)} trụ cột nội dung cho shop '{profile.name}'!",
            "profile_id": str(profile.id),
            "pillars": cleaned_pillars,
            "total_pillars": len(cleaned_pillars),
            "total_preset_topics": sum(len(p["topics"]) for p in cleaned_pillars)
        })


class AIGeneratePillarsAPIView(APIView):
    """AI (Gemini) tự động thiết kế bộ trụ cột nội dung độc đáo riêng biệt cho Shop."""
    def post(self, request):
        profile = get_request_profile(request)
        if not profile:
            return Response({"error": "Không tìm thấy hồ sơ Shop!"}, status=status.HTTP_404_NOT_FOUND)

        save_to_db = request.data.get("save_to_db", True)
        from apps.videos.content_engine import ai_generate_content_pillars
        pillars = ai_generate_content_pillars(profile)

        if save_to_db and pillars:
            profile.content_pillars = pillars
            profile.save(update_fields=["content_pillars", "updated_at"])

        return Response({
            "message": f"⚡ AI đã thiết kế thành công {len(pillars)} trụ cột nội dung cho shop '{profile.name}'!",
            "profile_id": str(profile.id),
            "pillars": pillars,
            "total_pillars": len(pillars),
            "total_preset_topics": sum(len(p.get("topics", [])) for p in pillars)
        })


class ResetContentPillarsAPIView(APIView):
    """Khôi phục bộ trụ cột nội dung mẫu chuẩn theo ngành hàng của Shop."""
    def post(self, request):
        profile = get_request_profile(request)
        if not profile:
            return Response({"error": "Không tìm thấy hồ sơ Shop!"}, status=status.HTTP_404_NOT_FOUND)

        from apps.videos.content_engine import get_initial_template_pillars
        initial = get_initial_template_pillars(profile)
        profile.content_pillars = initial
        profile.save(update_fields=["content_pillars", "updated_at"])

        return Response({
            "message": f"🔄 Đã khôi phục bộ trụ cột mẫu chuẩn ngành '{profile.niche}' cho shop '{profile.name}'!",
            "profile_id": str(profile.id),
            "pillars": initial,
            "total_pillars": len(initial),
            "total_preset_topics": sum(len(p.get("topics", [])) for p in initial)
        })


class GenerateIdeasAPIView(APIView):
    """Cỗ máy sinh hàng loạt ý tưởng video ngắn mới lạ bằng AI (Gemini) theo từng Shop."""
    def post(self, request):
        pillar_key = request.data.get("pillar", "").strip() or None
        count = int(request.data.get("count", 10))
        keyword = request.data.get("keyword", "").strip() or None

        profile = get_request_profile(request)
        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        ideas = generate_unlimited_content_ideas(
            api_key=api_key,
            pillar_key=pillar_key,
            count=count,
            custom_keyword=keyword,
            profile=profile
        )

        return Response({
            "profile_id": str(profile.id) if profile else None,
            "profile_name": profile.name if profile else "Shop",
            "pillar": pillar_key,
            "count": len(ideas),
            "ideas": ideas
        })


class GenerateScriptAPIView(APIView):
    """Sinh kịch bản Voiceover chi tiết + Hook Title và tùy chọn lưu vào kho kịch bản theo Profile Shop."""
    def post(self, request):
        topic = request.data.get("topic", "").strip()
        if not topic:
            return Response({"error": "Vui lòng cung cấp chủ đề video!"}, status=status.HTTP_400_BAD_REQUEST)

        target_seconds = int(request.data.get("target_seconds", 40))
        save_to_db = request.data.get("save_to_db", True)
        profile = get_request_profile(request)

        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        try:
            hook_title, script_text, word_count = generate_full_script_with_hook(
                api_key=api_key,
                topic=topic,
                target_seconds=target_seconds,
                profile=profile
            )
        except Exception as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        script_obj_id = None
        if save_to_db:
            script_obj = VideoScript.objects.create(
                profile=profile,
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


class TTSVoicesAPIView(APIView):
    """Lấy danh sách toàn bộ các giọng đọc hỗ trợ (Tích hợp từ XaoVideo Pro & VieNeu-TTS)."""
    def get(self, request):
        try:
            from .voice_manager import get_all_available_voices
            voices = get_all_available_voices()
            return Response({"voices": voices, "total": len(voices)})
        except Exception as e:
            print(f"⚠️ Lỗi lấy danh sách giọng: {e}")
            return Response({"voices": [
                {
                    "id": "Adam bựa",
                    "name": "Adam bựa (Nam · Miền Bắc)",
                    "gender": "male",
                    "region": "Miền Bắc",
                    "style": "bua_viral",
                    "style_display": "Hài hước, giật gân (Viral TikTok)",
                    "description": "Nam · Bắc · Phong cách tự nhiên hài hước viral",
                    "badge": "🔥 Hot Viral",
                    "is_default": True
                },
                {
                    "id": "Trúc Ly",
                    "name": "Trúc Ly (Nữ · Miền Bắc)",
                    "gender": "female",
                    "region": "Miền Bắc",
                    "style": "tu_nhien",
                    "style_display": "Tự nhiên, đời thường",
                    "description": "Nữ · Bắc · Phong cách tự nhiên ngọt ngào",
                    "badge": "🌟 Ngọt ngào",
                    "is_default": False
                },
                {
                    "id": "vi-VN-NamMinhNeural",
                    "name": "Nam Minh (Nam miền Bắc)",
                    "gender": "male",
                    "region": "Miền Bắc",
                    "style": "tu_nhien",
                    "style_display": "Chuẩn mực",
                    "description": "Giọng nam trầm ấm, chững chạc, uy tín.",
                    "badge": "⚡ Nhanh",
                    "is_default": False
                }
            ], "total": 3})


class TTSGenerateAPIView(APIView):
    """
    Sinh file âm thanh từ văn bản:
    - Người dùng tự nhập văn bản, hoặc
    - Lấy văn bản từ AI kịch bản vừa sinh.
    Trả về đường dẫn file âm thanh, thời lượng, số từ để nghe thử hoặc tải về.
    """
    def post(self, request):
        text = request.data.get("text", "").strip()
        if not text:
            return Response({"error": "Vui lòng nhập nội dung văn bản cần đọc!"}, status=status.HTTP_400_BAD_REQUEST)

        voice = request.data.get("voice", "vi-VN-NamMinhNeural").strip()
        speed_raw = request.data.get("speed", 1.25)
        try:
            speed = float(speed_raw)
        except (ValueError, TypeError):
            speed = 1.25

        title = request.data.get("title", "").strip()
        save_to_script = request.data.get("save_to_script", False)

        # Chuẩn bị đường dẫn thư mục lưu trữ media
        tts_dir = settings.MEDIA_ROOT / "audio" / "tts"
        os.makedirs(tts_dir, exist_ok=True)

        filename = f"tts_{int(time.time())}_{uuid.uuid4().hex[:6]}.mp3"
        output_path = str(tts_dir / filename)

        sentences_info = []
        try:
            output_path, sentences_info, duration = generate_tts_audio_with_alignment(
                text=text, voice_id=voice, output_path=output_path, speed=speed
            )
            # Tự động lưu file metadata JSON đi kèm để tái sử dụng mốc thời gian căn chỉnh từng câu
            meta_json_path = output_path.rsplit('.', 1)[0] + '.json'
            try:
                with open(meta_json_path, 'w', encoding='utf-8') as f_meta:
                    json.dump({
                        "text": text,
                        "voice": voice,
                        "speed": speed,
                        "duration": duration,
                        "sentences_info": sentences_info
                    }, f_meta, ensure_ascii=False, indent=2)
            except Exception as ex_m:
                print(f"⚠️ Lỗi lưu metadata JSON cho TTS: {ex_m}")
        except Exception as e:
            return Response({"error": f"Lỗi sinh giọng đọc AI: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            return Response({"error": "Không thể tạo file âm thanh, vui lòng thử lại!"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        if not duration or duration <= 0:
            duration = get_duration(output_path)
        file_size = os.path.getsize(output_path)
        word_count = len(text.split())

        relative_url = f"{settings.MEDIA_URL.rstrip('/')}/audio/tts/{filename}"
        request_host = request.build_absolute_uri('/')[:-1]
        audio_url = f"{request_host}{relative_url}"

        script_id = None
        if save_to_script:
            script_obj = VideoScript.objects.create(
                topic=title or text[:60],
                target_duration=int(duration),
                target_words=word_count,
                content=text,
                model_used=f"tts-{voice}"
            )
            script_id = str(script_obj.id)

        return Response({
            "success": True,
            "filename": filename,
            "audio_url": audio_url,
            "relative_url": relative_url,
            "duration": round(duration, 2),
            "file_size": file_size,
            "word_count": word_count,
            "voice": voice,
            "speed": speed,
            "text": text,
            "sentences_info": sentences_info,
            "script_id": script_id
        }, status=status.HTTP_201_CREATED)


class TTSAIScriptAPIView(APIView):
    """
    Nhờ AI (9Router / Gemini) sáng tạo nội dung kịch bản theo yêu cầu của người dùng,
    tự động thích ứng linh hoạt theo Hồ sơ Thương hiệu & Ngành hàng (Brand Profile).
    """
    def post(self, request):
        prompt = request.data.get("prompt", "").strip() or request.data.get("topic", "").strip()
        if not prompt:
            return Response({"error": "Vui lòng nhập chủ đề hoặc yêu cầu kịch bản!"}, status=status.HTTP_400_BAD_REQUEST)

        style = request.data.get("style", "ban_hang").strip()
        target_seconds = int(request.data.get("target_seconds", 40))

        min_words = int(target_seconds * 2.5)
        max_words = int(target_seconds * 3.2)

        # Lấy BrandProfile hiện hành hoặc theo profile_id truyền lên
        profile_id = request.data.get("profile_id")
        from apps.core.models import BrandProfile, get_active_profile
        if profile_id:
            profile = BrandProfile.objects.filter(id=profile_id).first() or get_active_profile()
        else:
            profile = get_active_profile()

        b_name = profile.name
        b_niche = profile.niche
        b_products = profile.main_products
        b_usp = profile.usp_highlights
        b_cta = profile.default_cta
        b_custom = profile.custom_prompt_instructions

        style_descriptions = {
            "ban_hang": f"Phong cách bán hàng thực chiến chốt sale, làm nổi bật lợi thế sản phẩm ({b_usp}), cam kết kiểm tra hàng thoải mái, chuẩn xưởng của {b_name}.",
            "tam_su": f"Phong cách tâm sự mộc mạc, chân thành, chia sẻ trải nghiệm thực tế với ngành {b_niche}, đồng cảm với nỗi niềm khách hàng.",
            "hai_huoc": "Phong cách dí dỏm, năng lượng cao, mở đầu cuốn hút, bắt trend TikTok, giữ chân người xem trong 3 giây đầu.",
            "ky_thuat": f"Phong cách chuyên gia hướng dẫn chi tiết cách chọn và sử dụng sản phẩm {b_products} hiệu quả nhất.",
            "khuyen_mai": f"Phong cách thông báo ưu đãi sốc: giảm giá, miễn phí vận chuyển tận nơi, số lượng có hạn từ {b_name}."
        }
        chosen_style_desc = style_descriptions.get(style, style_descriptions["ban_hang"])

        base_sys_prompt = profile.get_effective_system_prompt()
        system_instruction = f"""{base_sys_prompt}

YÊU CẦU KỊCH BẢN CHO VIDEO NÀY:
- Phong cách: {chosen_style_desc}
- Độ dài mục tiêu: Khoảng {min_words} đến {max_words} từ tiếng Việt (thời lượng ~{target_seconds} giây).
- Kết thúc bằng lời kêu gọi mua hàng: "{b_cta}"
- Cấu trúc bắt buộc:
  + Dòng 1: [HOOK] Tiêu đề ngắn dưới 8 từ (viết HOA).
  + Dòng 2 trở đi: Lời đọc voiceover thuần túy, KHÔNG dùng các ký hiệu [Cảnh 1], [Nhạc], (chú thích), dấu hoa thị (*), dấu gạch đầu dòng. Viết câu văn gãy gọn, có ngắt nghỉ tự nhiên để AI Text-to-Speech đọc mượt nhất.
"""
        from apps.core.ai_client import call_ai_chat
        try:
            ai_output = call_ai_chat(prompt=prompt, system_prompt=system_instruction)
        except Exception as e:
            return Response({"error": f"Lỗi gọi AI: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        lines = [line.strip() for line in (ai_output or "").strip().split("\n") if line.strip()]
        hook_title = ""
        script_body = ""

        if lines:
            if lines[0].startswith("[HOOK]") or lines[0].isupper() or len(lines[0].split()) <= 10:
                hook_title = lines[0].replace("[HOOK]", "").strip()
                script_body = " ".join(lines[1:])
            else:
                script_body = " ".join(lines)

        if not script_body:
            script_body = ai_output.strip()

        word_count = len(script_body.split())
        est_seconds = round(word_count / 2.8, 1)

        return Response({
            "success": True,
            "hook_title": hook_title,
            "script": script_body,
            "word_count": word_count,
            "estimated_seconds": est_seconds,
            "prompt": prompt,
            "style": style
        })


class TTSHistoryAPIView(APIView):
    """Lấy danh sách các file âm thanh TTS đã sinh gần đây."""
    def get(self, request):
        tts_dir = settings.MEDIA_ROOT / "audio" / "tts"
        if not os.path.exists(tts_dir):
            return Response({"history": []})

        files = []
        request_host = request.build_absolute_uri('/')[:-1]

        for entry in os.scandir(tts_dir):
            if entry.is_file() and entry.name.endswith(".mp3"):
                stat = entry.stat()
                relative_url = f"{settings.MEDIA_URL.rstrip('/')}/audio/tts/{entry.name}"
                files.append({
                    "filename": entry.name,
                    "audio_url": f"{request_host}{relative_url}",
                    "relative_url": relative_url,
                    "size": stat.st_size,
                    "created_at": stat.st_mtime
                })

        files.sort(key=lambda x: x["created_at"], reverse=True)
        return Response({"history": files[:25]})




class CoverStyleAPIView(APIView):
    """Danh sách mẫu, font và kiểu ảnh bìa hiện tại của shop (cho màn hình Cấu Hình Shop)."""

    def get(self, request):
        from apps.core.models import get_request_profile
        from .cover import PRESETS, DEFAULT_STYLE, resolve_style, list_cover_fonts
        profile = get_request_profile(request)
        return Response({
            "presets": [{"id": k, "label": v["label"], **{kk: vv for kk, vv in v.items() if kk != "label"}} for k, v in PRESETS.items()],
            "fonts": [{"id": f["id"], "label": f["label"], "custom": f["custom"]} for f in list_cover_fonts()],
            "defaults": DEFAULT_STYLE,
            "style": resolve_style(profile),
        })


class CoverPreviewAPIView(APIView):
    """Dựng ảnh bìa xem trước theo kiểu đang chỉnh (chưa lưu), từ khung hình thật gần nhất của shop."""

    def post(self, request):
        import base64
        import io
        from PIL import Image
        from apps.core.models import get_request_profile
        from .cover import render_style_preview

        profile = get_request_profile(request)
        style = request.data.get("style") or {}
        if not isinstance(style, dict):
            style = {}
        data = render_style_preview(profile, style, (request.data.get("hook_text") or "").strip())
        if not data:
            return Response({"error": "Không dựng được ảnh xem trước."}, status=status.HTTP_400_BAD_REQUEST)
        img = Image.open(io.BytesIO(data)).convert("RGB").resize((540, 960))
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=82)
        return Response({"image": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")})


class CoverFontUploadAPIView(APIView):
    """Tải lên font riêng (.ttf/.otf) để dùng cho ảnh bìa. Chỉ nhận font hiển thị được tiếng Việt."""
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        import re
        from .cover import custom_fonts_dir, _supports_vietnamese, list_cover_fonts, _font_cache
        f = request.FILES.get("font")
        if not f:
            return Response({"error": "Vui lòng chọn file font (.ttf hoặc .otf)."}, status=status.HTTP_400_BAD_REQUEST)
        if not f.name.lower().endswith((".ttf", ".otf")):
            return Response({"error": "Chỉ nhận file .ttf hoặc .otf."}, status=status.HTTP_400_BAD_REQUEST)
        if f.size > 8 * 1024 * 1024:
            return Response({"error": "File font quá lớn (tối đa 8 MB)."}, status=status.HTTP_400_BAD_REQUEST)
        safe = re.sub(r"[^A-Za-z0-9._-]+", "_", f.name)
        dest = os.path.join(custom_fonts_dir(), safe)
        with open(dest, "wb") as out:
            for chunk in f.chunks():
                out.write(chunk)
        _font_cache.pop(dest, None)
        if not _supports_vietnamese(dest):
            os.remove(dest)
            return Response({"error": "Font này không hiển thị được tiếng Việt có dấu nên không dùng được. Hãy chọn font khác."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"message": f"Đã thêm font {safe}.", "fonts": [{"id": x["id"], "label": x["label"], "custom": x["custom"]} for x in list_cover_fonts()]})

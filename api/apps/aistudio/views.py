import io
import uuid
from decimal import Decimal, InvalidOperation

from django.core.files.base import ContentFile
from django.shortcuts import get_object_or_404
from PIL import Image, ImageOps, UnidentifiedImageError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.models import get_request_profile, set_dynamic_constant

from . import providers, runner, scripting
from .catalog import VIDEO_MODELS, public_catalog
from .models import AIAsset, AIWorkflow, AIWorkflowRun

MAX_IMAGE_BYTES = 20 * 1024 * 1024


def _bad(message, **extra):
    return Response({"error": message, **extra}, status=status.HTTP_400_BAD_REQUEST)


def _workflow(request, pk):
    return get_object_or_404(AIWorkflow, id=pk, profile=get_request_profile(request))


def _workflow_json(wf, full=True):
    out = {"id": str(wf.id), "name": wf.name, "updated_at": wf.updated_at}
    if full:
        ids = [n.get("data", {}).get("asset_id") for n in wf.graph.get("nodes", []) if n.get("type") == "image"]
        assets = AIAsset.objects.filter(profile=wf.profile, id__in=[i for i in ids if runner._is_uuid(i)])
        out.update(graph=wf.graph, assets={str(a.id): runner.asset_json(a) for a in assets}, state=runner.workflow_state(wf))
    return out


def _valid_graph(graph):
    return (isinstance(graph, dict)
            and all(isinstance(graph.get(k, []), list) for k in ("nodes", "edges"))
            and all(isinstance(n, dict) and n.get("id") and isinstance(n.get("data", {}), dict) for n in graph.get("nodes", []))
            and all(isinstance(e, dict) for e in graph.get("edges", [])))


class SettingsView(APIView):
    def get(self, request):
        return Response({
            "models": public_catalog(),
            "has_key": any(providers.is_ready(m["provider"]) for m in VIDEO_MODELS.values()),
            "key_tail": providers.apivn_key()[-4:],
            "daily_limit": float(runner.daily_limit()),
            "spent_today": float(runner.spent_today()),
        })

    def post(self, request):
        try:
            limit = Decimal(str(request.data.get("daily_limit")))
        except InvalidOperation:
            return _bad("Hạn mức không hợp lệ.")
        if not limit.is_finite() or not 0 <= limit <= 100_000_000:
            return _bad("Hạn mức phải từ 0 đến 100.000.000đ.")
        set_dynamic_constant(runner.DAILY_LIMIT_KEY, str(int(limit)), description="Hạn mức chi mỗi ngày cho AI tạo video (đồng)")
        return self.get(request)


class KeyView(APIView):
    """Lưu hoặc gỡ key apivn.vn của AI Studio. Key không bao giờ được trả ngược ra giao diện."""
    def post(self, request):
        key = str(request.data.get("key") or "").strip()
        if not 16 <= len(key) <= 300 or not key.isascii() or any(c.isspace() for c in key):
            return _bad("Key không đúng dạng. Chép nguyên key từ apivn.vn rồi dán vào.")
        try:
            providers.check_apivn_key(key)
        except providers.ProviderError as e:
            return _bad(str(e))
        if not set_dynamic_constant(providers.APIVN_KEY_NAME, key, description="Key apivn.vn riêng cho AI Studio"):
            return _bad("Chưa lưu được key vào máy.")
        return SettingsView().get(request)

    def delete(self, request):
        set_dynamic_constant(providers.APIVN_KEY_NAME, "", description="Key apivn.vn riêng cho AI Studio")
        return SettingsView().get(request)


class ScriptView(APIView):
    """AI viết kịch bản chia cảnh từ một ý tưởng. Không tạo ảnh hay clip."""
    def post(self, request):
        idea = str(request.data.get("idea") or "").strip()[:1500]
        if len(idea) < 5:
            return _bad("Nhập ý tưởng video trước đã.")
        try:
            count = int(request.data.get("scenes") or 5)
        except (TypeError, ValueError):
            return _bad("Số cảnh không hợp lệ.")
        if not 2 <= count <= scripting.MAX_SCENES:
            return _bad(f"Số cảnh phải từ 2 đến {scripting.MAX_SCENES}.")
        try:
            return Response(scripting.write_script(get_request_profile(request), idea, count, request.data.get("talk") is not False))
        except scripting.ScriptError as e:
            return Response({"error": str(e)}, status=status.HTTP_502_BAD_GATEWAY)


class WorkflowListView(APIView):
    def get(self, request):
        items = AIWorkflow.objects.filter(profile=get_request_profile(request))[:100]
        return Response([_workflow_json(w, full=False) for w in items])

    def post(self, request):
        graph = request.data.get("graph") or {}
        if not _valid_graph(graph):
            return _bad("Dữ liệu canvas không hợp lệ.")
        wf = AIWorkflow.objects.create(
            profile=get_request_profile(request), graph=graph,
            name=str(request.data.get("name") or "Video AI mới").strip()[:150])
        return Response(_workflow_json(wf), status=status.HTTP_201_CREATED)


class WorkflowDetailView(APIView):
    def get(self, request, pk):
        return Response(_workflow_json(_workflow(request, pk)))

    def patch(self, request, pk):
        wf = _workflow(request, pk)
        if "graph" in request.data:
            if not _valid_graph(request.data["graph"]):
                return _bad("Dữ liệu canvas không hợp lệ.")
            wf.graph = request.data["graph"]
        if str(request.data.get("name") or "").strip():
            wf.name = str(request.data["name"]).strip()[:150]
        wf.save()
        return Response(_workflow_json(wf, full=False))

    def delete(self, request, pk):
        wf = _workflow(request, pk)
        runner.sweep_interrupted(wf)
        if wf.runs.filter(status__in=AIWorkflowRun.ACTIVE).exists():
            return _bad("Canvas đang chạy, hãy dừng trước khi xóa.")
        wf.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class WorkflowStateView(APIView):
    def get(self, request, pk):
        return Response(runner.workflow_state(_workflow(request, pk)))


class WorkflowRunView(APIView):
    """dry_run=true chỉ trả giá; chạy thật phải gửi kèm approved_cost mà người dùng đã đồng ý."""
    def post(self, request, pk):
        wf = _workflow(request, pk)
        is_mock = request.data.get("mode") != "live"
        target = request.data.get("target") or None
        force = [str(i) for i in request.data.get("force") or []]
        images_only = request.data.get("images_only") is True
        try:
            if request.data.get("dry_run"):
                plan = runner.build_plan(wf, is_mock, target, force, images_only)
                return Response({
                    "cost": float(plan["cost"]),
                    "to_run": len(plan["to_run"]),
                    "reused": len(plan["reused"]),
                    "left_today": float(runner.daily_limit() - runner.spent_today()),
                })
            approved = request.data.get("approved_cost")
            approved = None if approved is None else Decimal(str(approved))
            run = runner.start_run(wf, is_mock, target, force, approved, images_only)
        except InvalidOperation:
            return _bad("Giá xác nhận không hợp lệ.")
        except runner.GraphError as e:
            return _bad(str(e), node_id=e.node_id)
        return Response({"started": bool(run), "state": runner.workflow_state(wf)}, status=status.HTTP_202_ACCEPTED)


class WorkflowCancelView(APIView):
    def post(self, request, pk):
        wf = _workflow(request, pk)
        wf.runs.filter(status=AIWorkflowRun.Status.RUNNING).update(status=AIWorkflowRun.Status.CANCELLING)
        return Response(runner.workflow_state(wf))


class AssetListView(APIView):
    def get(self, request):
        items = AIAsset.objects.filter(profile=get_request_profile(request), kind="image")[:60]
        return Response([runner.asset_json(a) for a in items])

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return _bad("Chưa chọn ảnh.")
        if upload.size > MAX_IMAGE_BYTES:
            return _bad("Ảnh lớn hơn 20MB.")
        try:
            with Image.open(upload) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((2048, 2048))
                buf = io.BytesIO()
                im.save(buf, "JPEG", quality=93)
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            return _bad("File này không phải ảnh đọc được (dùng JPG, PNG hoặc WEBP).")
        asset = AIAsset(profile=get_request_profile(request), kind="image")
        asset.file.save(f"upload_{uuid.uuid4().hex[:12]}.jpg", ContentFile(buf.getvalue()))
        return Response(runner.asset_json(asset), status=status.HTTP_201_CREATED)


class AssetToLibraryView(APIView):
    """Đưa clip vào kho footage (có basket) hoặc kho thành phẩm (không có basket)."""
    def post(self, request, pk):
        profile = get_request_profile(request)
        asset = get_object_or_404(AIAsset, id=pk, profile=profile, kind="video")
        if asset.is_mock:
            return _bad("Đây là clip giả lập, không đưa vào kho để tránh đăng nhầm.")
        obj = runner.copy_to_library(asset, profile, str(request.data.get("title") or "Clip AI"), request.data.get("basket"))
        return Response({"id": str(obj.id), "title": obj.title}, status=status.HTTP_201_CREATED)

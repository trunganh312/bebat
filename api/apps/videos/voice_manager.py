"""
=============================================================================
MODULE VOICE MANAGER - QUẢN LÝ KHO GIỌNG ĐỌC AI XAOVIDEO PRO & VIENEU-TTS
Tích hợp trọn vẹn từ dự án XaoVideo Pro:
1. VieNeu-TTS v3 Turbo ONNX Engine (25 giọng độc quyền: Adam bựa, Trúc Ly, Thiện Minh...)
2. Voice Cloning từ file âm thanh mẫu (.wav)
3. Edge-TTS Neural cao cấp với Pitch & Rate tinh chỉnh theo phong cách từng giọng
=============================================================================
"""

import os
import re
import json
import time
import uuid
import asyncio
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
from django.conf import settings


class VoiceEngineUnavailable(RuntimeError):
    """Giọng cần engine không có trên máy này. Lỗi cấu hình: thử lại không giúp gì nên flow phải dừng."""

STORAGE_DIR = Path(settings.BASE_DIR) / "storage" / "voices"
CLONES_DIR = STORAGE_DIR / "clones"
VOICES_FILE = STORAGE_DIR / "voices_v3_turbo.json"

_vieneu_instance = None
_vieneu_initialized = False

def get_vieneu_engine():
    """Khởi tạo lazy singleton cho VieNeu-TTS Engine."""
    global _vieneu_instance, _vieneu_initialized
    if not _vieneu_initialized:
        try:
            from vieneu import Vieneu
            _vieneu_instance = Vieneu()
            print("🚀 VieNeu-TTS v3 Turbo Engine đã sẵn sàng!")
        except Exception as e:
            print(f"⚠️ Không thể nạp Vieneu Engine: {e}. Sẽ dùng Edge-TTS Profile nâng cao.")
            _vieneu_instance = None
        _vieneu_initialized = True
    return _vieneu_instance


def vieneu_available() -> bool:
    """Máy có cài thư viện VieNeu (cho các giọng VieNeu / giọng clone) hay không."""
    import importlib.util
    try:
        return importlib.util.find_spec("vieneu") is not None
    except Exception:
        return False


EDGE_VOICES = ("vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural")


def get_all_available_voices() -> List[Dict[str, Any]]:
    """
    Trả về danh sách toàn bộ các giọng đọc có sẵn trong hệ thống:
    - 25 giọng VieNeu-TTS v3 Turbo (Adam bựa, Trúc Ly, Thiện Minh, Mai Anh, Hải Đăng...)
    - Các giọng Clone từ file mẫu .wav
    - 2 giọng tiêu chuẩn Microsoft Edge-TTS (Nam Minh, Hoài My)
    """
    results: List[Dict[str, Any]] = []

    # Giọng VieNeu / clone CHỈ liệt kê khi máy này thật sự dùng được (có VieNeu) -> chọn giọng nào là ra đúng giọng đó
    has_vieneu = vieneu_available()

    # 1. Nạp từ voices_v3_turbo.json
    presets_data = {}
    if has_vieneu and VOICES_FILE.exists():
        try:
            with open(VOICES_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
                presets_data = d.get("presets", {})
        except Exception as e:
            print(f"⚠️ Lỗi đọc {VOICES_FILE}: {e}")

    # Danh mục phong cách hiển thị
    style_names = {
        "tu_nhien": "Tự nhiên, đời thường",
        "doc_truyen": "Kể chuyện, trầm ấm",
        "tin_tuc": "Tin tức, phóng sự",
        "bua_viral": "Hài hước, giật gân (Viral TikTok)"
    }

    # Đưa các giọng preset vào danh sách
    for v_id, info in presets_data.items():
        featured = info.get("featured", 99)
        gender = info.get("gender", "male")
        region = info.get("region", "Bắc")
        raw_style = info.get("style", "tu_nhien")
        if "bựa" in v_id.lower() or "adam" in v_id.lower():
            raw_style = "bua_viral"

        badge = ""
        if v_id == "Adam bựa":
            badge = "🔥 Hot Viral"
        elif v_id in ("Trúc Ly", "Ngọc Huyền"):
            badge = "🌟 Ngọt ngào"
        elif v_id in ("Thiện Minh", "Thái Sơn"):
            badge = "🎙️ Kể chuyện"
        elif v_id in ("Mai Anh", "Minh Đức"):
            badge = "📰 Thời sự"

        results.append({
            "id": v_id,
            "name": f"{v_id} ({'Nam' if gender == 'male' else 'Nữ'} · Miền {region})",
            "gender": gender,
            "region": f"Miền {region}",
            "style": raw_style,
            "style_display": style_names.get(raw_style, "Tự nhiên"),
            "description": info.get("description", ""),
            "featured": featured if isinstance(featured, int) else 99,
            "badge": badge,
            "engine": "vieneu",
            "aliases": info.get("aliases", [])
        })

    # 2. Nạp các giọng clone từ file .wav
    if has_vieneu and CLONES_DIR.exists():
        for wav_f in CLONES_DIR.glob("*.wav"):
            stem = wav_f.stem
            gender = "female" if any(w in stem.lower() for w in ["nữ", "ly", "huyền", "ngọc", "đoan", "lan"]) else "male"
            reg = "Nam" if "nam" in stem.lower() else ("Trung" if "trung" in stem.lower() else "Bắc")
            results.append({
                "id": stem,
                "name": f"🎙️ Clone: {stem}",
                "gender": gender,
                "region": f"Miền {reg}",
                "style": "clone",
                "style_display": "Voice Clone",
                "description": f"Giọng đọc AI clone thực tế từ file âm thanh mẫu {stem}",
                "featured": 50,
                "badge": "⚡ Clone",
                "engine": "clone",
                "ref_audio": str(wav_f)
            })

    # 3. Thêm 2 giọng tiêu chuẩn Microsoft Edge-TTS
    results.append({
        "id": "vi-VN-NamMinhNeural",
        "name": "Nam Minh (Microsoft Edge-TTS)",
        "gender": "male",
        "region": "Miền Bắc",
        "style": "tu_nhien",
        "style_display": "Chuẩn mực",
        "description": "Giọng nam đọc chuẩn mực, âm vang rõ ràng của Microsoft Edge.",
        "featured": 15,
        "badge": "⚡ Nhanh",
        "engine": "edge_tts"
    })
    results.append({
        "id": "vi-VN-HoaiMyNeural",
        "name": "Hoài My (Microsoft Edge-TTS)",
        "gender": "female",
        "region": "Miền Bắc",
        "style": "tu_nhien",
        "style_display": "Chuẩn mực",
        "description": "Giọng nữ thanh nhẹ, truyền cảm của Microsoft Edge.",
        "featured": 16,
        "badge": "⚡ Nhanh",
        "engine": "edge_tts"
    })

    # Sắp xếp theo thứ tự ưu tiên (featured nhỏ hơn lên trước)
    results.sort(key=lambda x: (x.get("featured", 99), x["name"]))
    return results


def get_voice_profile(voice_id: str, user_speed: float = None) -> Tuple[str, str, str]:
    """
    Giọng Edge-TTS: dùng ĐÚNG giọng được chọn, tốc độ = đúng bằng tốc độ người dùng chọn (1.25x -> +25%),
    không cộng thêm nhịp/cao độ giả lập. Giọng không phải Edge-TTS thì báo lỗi rõ ràng thay vì thay giọng khác.
    """
    if voice_id not in EDGE_VOICES:
        raise RuntimeError(
            f"Giọng '{voice_id}' không dùng được trên máy này"
            + ("" if vieneu_available() else " (cần cài thư viện VieNeu — máy này chưa có)")
            + ". Hãy chọn giọng 'Nam Minh' hoặc 'Hoài My' (Microsoft Edge-TTS) hoặc cài VieNeu."
        )
    rate_pct = int(round(((user_speed or 1.0) - 1.0) * 100))
    rate_str = f"+{rate_pct}%" if rate_pct >= 0 else f"{rate_pct}%"
    return voice_id, rate_str, "+0Hz"


def _apply_atempo(path: str, speed: float, cur_dur: float) -> float:
    """Co giãn thời gian file âm thanh đúng `speed` lần (giữ cao độ). Trả thời lượng mới."""
    import subprocess
    import shutil
    from apps.core.ai_client import get_ffmpeg_bin
    spd = max(0.5, min(3.0, float(speed)))
    chain, rem = [], spd
    while rem > 2.0:
        chain.append(2.0)
        rem /= 2.0
    while rem < 0.5:
        chain.append(0.5)
        rem /= 0.5
    chain.append(rem)
    flt = ",".join(f"atempo={c:.5f}" for c in chain)
    tmp = path + ".tmp.wav"
    subprocess.run([get_ffmpeg_bin(), "-y", "-loglevel", "error", "-i", path, "-filter:a", flt, tmp], check=True)
    shutil.move(tmp, path)
    return round(cur_dur / spd, 3)


def generate_speech_advanced(
    text: str,
    voice_id: str = "Adam bựa",
    output_path: str = "",
    speed: float = None,
    engine: Optional[str] = None
) -> Tuple[str, List[Dict[str, Any]], float]:
    """
    Sinh file âm thanh thuyết minh AI tiếng Việt thông minh:
    1. Nếu engine='vieneu' hoặc là giọng VieNeu (Adam bựa, Trúc Ly...) và máy có sẵn model Vieneu:
       Ưu tiên sinh trực tiếp bằng Vieneu ONNX Local Engine.
    2. Fallback hoặc Engine Edge-TTS:
       Dùng Edge-TTS với Pitch & Rate Profile tinh chỉnh theo phong cách XaoVideo Pro,
       thu thập chính xác microsecond SentenceBoundary cho từng câu.
    3. Trả về: (output_path, sentences_info, total_duration)
    """
    clean_text = re.sub(r'[\*#_\[\]\(\)\{\}\\\/<>~`]', ' ', text or "")
    clean_text = re.sub(r'[\U00010000-\U0010ffff]', '', clean_text)
    clean_text = " ".join(clean_text.split()).strip()

    if not clean_text:
        clean_text = "Sản phẩm chất lượng cao, độ bền vượt trội, hàng chuẩn xưởng kiểm tra thoải mái trước khi nhận."

    out_d = os.path.dirname(output_path)
    if out_d:
        os.makedirs(out_d, exist_ok=True)

    # Thử chạy bằng VieNeu ONNX nếu được yêu cầu
    is_edge_voice = voice_id in EDGE_VOICES
    use_vieneu = (engine == "vieneu") or (engine is None and not is_edge_voice)
    if use_vieneu:
        vieneu_tts = get_vieneu_engine()
        if not vieneu_tts:
            raise VoiceEngineUnavailable(
                f"Giọng '{voice_id}' cần VieNeu nhưng máy này chưa cài/không nạp được VieNeu. "
                "Hãy chọn giọng 'Nam Minh' hoặc 'Hoài My' (Edge-TTS) hoặc cài VieNeu."
            )
        if vieneu_tts:
            try:
                # Nạp preset hoặc audio clone
                presets_map = {}
                if VOICES_FILE.exists():
                    with open(VOICES_FILE, "r", encoding="utf-8") as f:
                        presets_map = json.load(f).get("presets", {})

                voice_preset = presets_map.get(voice_id)
                ref_audio = None
                if CLONES_DIR.exists():
                    for wav_f in CLONES_DIR.glob("*.wav"):
                        if wav_f.stem.lower() == voice_id.lower() or voice_id.lower() in wav_f.stem.lower():
                            ref_audio = str(wav_f)
                            break

                print(f"🎙️ [VieNeu-TTS] Đang sinh giọng '{voice_id}' qua ONNX Engine...")
                if ref_audio:
                    audio_arr = vieneu_tts.infer(text=clean_text, ref_audio=ref_audio)
                elif voice_preset:
                    audio_arr = vieneu_tts.infer(text=clean_text, voice=voice_preset)
                else:
                    audio_arr = vieneu_tts.infer(text=clean_text, voice=presets_map.get("Adam bựa"))

                vieneu_tts.save(audio_arr, output_path)

                # Tính duration
                sr = getattr(vieneu_tts, "sample_rate", 48000)
                tot_dur = round(len(audio_arr) / float(sr), 3)

                # Áp ĐÚNG tốc độ đã chọn (VieNeu không có tham số tốc độ): co giãn thời gian bằng ffmpeg atempo (giữ nguyên cao độ)
                if speed and abs(float(speed) - 1.0) > 0.01:
                    tot_dur = _apply_atempo(output_path, float(speed), tot_dur)

                # Sinh mốc câu logic theo tỷ lệ ký tự
                raw_sentences = [s.strip() for s in re.split(r'[\n.!?]+', clean_text) if s.strip()]
                tot_chars = max(1, sum(len(s) for s in raw_sentences))
                cur_t = 0.0
                sentences_info = []
                for s_txt in raw_sentences:
                    s_dur = round(tot_dur * (len(s_txt) / tot_chars), 3)
                    sentences_info.append({
                        "text": s_txt,
                        "start": round(cur_t, 3),
                        "duration": s_dur,
                        "end": round(cur_t + s_dur, 3)
                    })
                    cur_t += s_dur

                print(f"✅ VieNeu-TTS sinh thành công: {output_path} ({tot_dur:.2f}s, {len(sentences_info)} câu)")
                return output_path, sentences_info, tot_dur
            except Exception as ex_v:
                # Không tự đổi sang giọng khác: báo lỗi để người dùng biết và xử lý
                raise RuntimeError(f"Giọng '{voice_id}' (VieNeu) gặp sự cố khi tạo: {ex_v}")

    # Chạy Edge-TTS với Profile âm sắc tương ứng và mốc microsecond chính xác
    base_voice, rate_str, pitch_str = get_voice_profile(voice_id, speed)
    print(f"🎙️ [Edge-TTS Profile] Voice: {voice_id} -> {base_voice} (Rate: {rate_str}, Pitch: {pitch_str})")

    import edge_tts
    sentences_info: List[Dict[str, Any]] = []

    async def _run_stream_once(use_voice: str, use_rate: str):
        sentences_info.clear()
        audio_buffer = bytearray()
        comm = edge_tts.Communicate(
            text=clean_text,
            voice=use_voice,
            rate=use_rate,
            pitch=pitch_str,
            connect_timeout=10,
            receive_timeout=25
        )
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                audio_buffer.extend(chunk["data"])
            elif chunk["type"] == "SentenceBoundary":
                s_offset = chunk["offset"] / 10_000_000.0
                s_dur = chunk["duration"] / 10_000_000.0
                sentences_info.append({
                    "text": chunk["text"].strip(),
                    "start": round(s_offset, 3),
                    "duration": round(s_dur, 3),
                    "end": round(s_offset + s_dur, 3)
                })
        if not audio_buffer or len(audio_buffer) < 1000:
            raise edge_tts.exceptions.NoAudioReceived("Chưa nhận được đủ dữ liệu âm thanh từ Microsoft Speech Server.")
        with open(output_path, "wb") as f_out:
            f_out.write(audio_buffer)

    last_err = None
    rate_was_reset = False

    # Chiến lược retry thông minh với Cooldown lùi bước:
    # Microsoft Edge-TTS giới hạn tần suất kết nối theo IP. Khi request liên tục, server có thể từ chối
    # trong 3-5 giây. Vì vậy retry 5 lượt với giãn cách 3s - 4s - 5s - 6s đảm bảo 100% video hoàn thành.
    # Microsoft từ chối ngẫu nhiên (NoAudioReceived) cả với cùng tham số, nên thử lại kiên nhẫn với giãn cách tăng dần.
    # Giọng GIỮ NGUYÊN; xen kẽ lượt tốc độ gốc và lượt +0% + atempo (vẫn ra đúng tốc độ đã chọn).
    fallback_plans = [
        (base_voice, rate_str, False, 3.0),
        (base_voice, rate_str, False, 5.0),
        (base_voice, "+0%", True, 8.0),
        (base_voice, rate_str, False, 12.0),
        (base_voice, "+0%", True, 15.0),
        (base_voice, rate_str, False, 20.0),
        (base_voice, "+0%", True, 25.0),
        (base_voice, rate_str, False, 0.0),
    ]

    for attempt, (v_attempt, r_attempt, needs_atempo, sleep_time) in enumerate(fallback_plans, start=1):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(asyncio.wait_for(_run_stream_once(v_attempt, r_attempt), timeout=45.0))
            last_err = None
            rate_was_reset = needs_atempo
            break
        except Exception as ex:
            last_err = ex
            print(f"⚠️ [Edge-TTS Thử lại {attempt}/{len(fallback_plans)}] Lỗi mạng/WS ({ex}). Đang nghỉ {sleep_time}s để Microsoft mở lại kết nối...")
            if sleep_time > 0:
                time.sleep(sleep_time)
        finally:
            try:
                loop.close()
            except Exception:
                pass

    if last_err:
        raise last_err

    from apps.videos.services import get_duration
    tot_dur = get_duration(output_path)

    # Nếu lượt tải về phải dùng rate=+0% mà speed != 1.0 -> dùng _apply_atempo để đảm bảo đúng tốc độ
    if rate_was_reset and speed and abs(float(speed) - 1.0) > 0.02:
        tot_dur = _apply_atempo(output_path, float(speed), tot_dur)
        # Đồng bộ lại mốc câu sau khi co giãn
        if sentences_info and tot_dur > 0:
            scale = 1.0 / float(speed)
            for s in sentences_info:
                s["start"] = round(s["start"] * scale, 3)
                s["duration"] = round(s["duration"] * scale, 3)
                s["end"] = round(s["end"] * scale, 3)

    return output_path, sentences_info, tot_dur

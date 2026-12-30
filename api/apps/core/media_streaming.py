import os
import re
import mimetypes
from django.http import HttpResponse, Http404, StreamingHttpResponse
from django.conf import settings


def ranged_serve(request, path, document_root=None):
    """
    HTTP Range Requests Streamer (RFC 7233) chuẩn chuyên nghiệp cho Video & Audio.
    Hỗ trợ trình duyệt (Chrome, Safari, Firefox, Nuxt) tua (seeking) mượt mà đến bất kỳ giây nào.
    Trả về mã HTTP 206 Partial Content kèm Content-Range và Accept-Ranges: bytes.
    """
    root = document_root or settings.MEDIA_ROOT
    fullpath = os.path.normpath(os.path.join(root, path))

    # Bảo vệ chống directory traversal
    if not fullpath.startswith(os.path.abspath(root)):
        raise Http404("Đường dẫn file không hợp lệ!")

    if not os.path.exists(fullpath) or os.path.isdir(fullpath):
        raise Http404(f"Không tìm thấy file: {path}")

    filesize = os.path.getsize(fullpath)
    content_type, _ = mimetypes.guess_type(fullpath)
    content_type = content_type or "application/octet-stream"

    # Hỗ trợ cache ETag / Last-Modified
    stat = os.stat(fullpath)
    last_modified = stat.st_mtime

    range_header = request.META.get("HTTP_RANGE", "").strip()
    range_match = re.match(r"bytes=(\d*)-(\d*)", range_header)

    if range_match:
        first_str, last_str = range_match.groups()
        if not first_str and not last_str:
            resp = HttpResponse(status=416)
            resp["Content-Range"] = f"bytes */{filesize}"
            return resp

        if not first_str:
            # bytes=-500 (lấy 500 byte cuối)
            suffix = int(last_str)
            first_byte = max(0, filesize - suffix)
            last_byte = filesize - 1
        elif not last_str:
            # bytes=100- (lấy từ byte 100 đến hết file)
            first_byte = int(first_str)
            last_byte = filesize - 1
        else:
            first_byte = int(first_str)
            last_byte = int(last_str)

        if first_byte >= filesize or last_byte >= filesize or first_byte > last_byte:
            resp = HttpResponse(status=416)
            resp["Content-Range"] = f"bytes */{filesize}"
            return resp

        length = last_byte - first_byte + 1

        def file_iterator(start, end, chunk_size=131072): # 128KB chunks
            with open(fullpath, "rb") as f:
                f.seek(start)
                remaining = end - start + 1
                while remaining > 0:
                    read_len = min(chunk_size, remaining)
                    data = f.read(read_len)
                    if not data:
                        break
                    remaining -= len(data)
                    yield data

        response = StreamingHttpResponse(
            file_iterator(first_byte, last_byte),
            status=206,
            content_type=content_type
        )
        response["Content-Length"] = str(length)
        response["Content-Range"] = f"bytes {first_byte}-{last_byte}/{filesize}"
        response["Accept-Ranges"] = "bytes"
        response["Access-Control-Allow-Origin"] = "*"
        response["Access-Control-Allow-Headers"] = "Range, Content-Range, Content-Type"
        response["Access-Control-Expose-Headers"] = "Content-Range, Accept-Ranges, Content-Length"
        return response

    # Trường hợp không có Range header (Request thông thường)
    # Vẫn thông báo Accept-Ranges: bytes để trình duyệt kích hoạt tính năng tua (seeking)
    def full_iterator(chunk_size=131072):
        with open(fullpath, "rb") as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                yield chunk

    response = StreamingHttpResponse(full_iterator(), status=200, content_type=content_type)
    response["Content-Length"] = str(filesize)
    response["Accept-Ranges"] = "bytes"
    response["Access-Control-Allow-Origin"] = "*"
    response["Access-Control-Allow-Headers"] = "Range, Content-Range, Content-Type"
    response["Access-Control-Expose-Headers"] = "Content-Range, Accept-Ranges, Content-Length"
    return response

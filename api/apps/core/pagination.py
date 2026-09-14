from rest_framework.pagination import PageNumberPagination

class StandardResultsSetPagination(PageNumberPagination):
    """
    Phân trang chuẩn hỗ trợ truyền ?page= & ?page_size= tùy chỉnh linh hoạt:
    - Mặc định: 24 clip / trang (vừa đẹp grid 3-4 cột)
    - Cho phép client tùy chỉnh page_size lên tới 1000 clip
    """
    page_size = 24
    page_size_query_param = 'page_size'
    max_page_size = 1000

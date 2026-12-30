import { defineNuxtPlugin } from '#app'
import { useToast } from '~/composables/useToast'

export default defineNuxtPlugin(() => {
  if (process.client) {
    const toast = useToast()

    // Lưu lại alert gốc của browser (nếu sau này cần debug)
    const originalAlert = window.alert

    // Intercept window.alert để chuyển đổi toàn bộ thông báo hệ thống sang Toast UI mượt mà
    window.alert = (message?: any) => {
      const msg = String(message ?? '').trim()
      if (!msg) return

      const lower = msg.toLowerCase()

      // Tự động nhận diện loại thông báo dựa trên nội dung & icon
      if (
        msg.includes('🎉') ||
        msg.includes('✅') ||
        msg.includes('✨') ||
        lower.includes('thành công') ||
        lower.includes('hoàn thành') ||
        lower.includes('hoàn tất') ||
        lower.includes('sẵn sàng') ||
        lower.includes('đã lưu') ||
        lower.includes('đã xóa') ||
        lower.includes('đã kích hoạt')
      ) {
        toast.success(msg)
      } else if (
        msg.includes('❌') ||
        lower.includes('lỗi') ||
        lower.includes('thất bại') ||
        lower.includes('error') ||
        lower.includes('failed') ||
        lower.includes('không thể')
      ) {
        toast.error(msg)
      } else if (
        msg.includes('⚠️') ||
        msg.includes('💡') ||
        lower.includes('cảnh báo') ||
        lower.includes('chú ý') ||
        lower.includes('vui lòng') ||
        lower.includes('yêu cầu')
      ) {
        toast.warning(msg)
      } else {
        toast.info(msg)
      }
    }
  }
})

<template>
  <div class="min-h-screen bg-slate-900 text-slate-100 py-12 px-4 sm:px-6 lg:px-8 font-sans">
    <div class="max-w-4xl mx-auto bg-slate-950 border border-slate-800 rounded-2xl p-8 sm:p-12 shadow-2xl">
      <!-- HEADER WITH APP ICON CLEARLY DISPLAYED (MANDATORY REQUIREMENT) -->
      <div class="flex items-center space-x-4 pb-6 border-b border-slate-800">
        <img src="/icon.png" alt="Bebat Studio Official App Icon" class="w-14 h-14 rounded-2xl shadow-lg border border-sky-500/30 object-cover flex-shrink-0" />
        <div>
          <h1 class="text-2xl sm:text-3xl font-extrabold text-white">Terms of Service / Điều Khoản Dịch Vụ</h1>
          <p class="text-xs text-slate-400 mt-1 font-mono">Bebat Studio SaaS Platform • Effective Date: January 1, 2026 • Last Updated: November 2026</p>
        </div>
      </div>

      <!-- LANGUAGE SELECTOR -->
      <div class="mt-6 flex space-x-2 bg-slate-900 p-1.5 rounded-xl border border-slate-800 w-fit">
        <button
          @click="activeLang = 'en'"
          class="px-4 py-1.5 rounded-lg text-xs font-bold transition-all"
          :class="activeLang === 'en' ? 'bg-sky-500 text-slate-950 shadow' : 'text-slate-400 hover:text-white'"
        >
          English (Official)
        </button>
        <button
          @click="activeLang = 'vi'"
          class="px-4 py-1.5 rounded-lg text-xs font-bold transition-all"
          :class="activeLang === 'vi' ? 'bg-sky-500 text-slate-950 shadow' : 'text-slate-400 hover:text-white'"
        >
          Tiếng Việt
        </button>
      </div>

      <!-- ENGLISH CONTENT (FOR TIKTOK AUDITORS) -->
      <div v-if="activeLang === 'en'" class="mt-8 space-y-6 text-sm text-slate-300 leading-relaxed">
        <p>
          Please read these Terms of Service ("Terms") carefully before using the <strong>Bebat Studio</strong> software platform operated by <strong>BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.</strong> ("we," "our," or "the Platform").
        </p>

        <div class="p-4 bg-sky-950/40 border border-sky-500/40 rounded-xl text-sky-300">
          <h4 class="font-bold text-sm mb-1">Commercial Application Notice</h4>
          <p class="text-xs text-sky-200/90 m-0">
            Bebat Studio is a commercial software-as-a-service application developed for businesses, content creators, and e-commerce merchants. By connecting your social media or creator accounts (including TikTok, YouTube, and Meta accounts), you confirm that you have the full authority to manage and publish promotional content for your brand.
          </p>
        </div>

        <h2 class="text-lg font-bold text-white border-l-4 border-sky-500 pl-3 pt-2">1. Acceptance of Terms</h2>
        <p>
          By accessing our website, creating an account, or authorizing our platform through third-party APIs (including TikTok OAuth), you acknowledge that you have read, understood, and agreed to be bound by these Terms and our <NuxtLink to="/privacy" class="text-sky-400 underline">Privacy Policy</NuxtLink>.
        </p>

        <h2 class="text-lg font-bold text-white border-l-4 border-sky-500 pl-3 pt-2">2. Description of Services</h2>
        <p>
          Bebat Studio provides digital media software tools enabling users to:
        </p>
        <ul class="list-disc pl-5 space-y-1">
          <li>Upload, process, and remix 9:16 vertical video assets using automated video composition tools.</li>
          <li>Generate audio narrations, hook headers, and subtitles tailored for promotional marketing.</li>
          <li>Connect authorized TikTok accounts through official Content Posting APIs to schedule and publish video posts.</li>
          <li>Attach approved e-commerce product anchors and links to promotional video content.</li>
        </ul>

        <h2 class="text-lg font-bold text-white border-l-4 border-sky-500 pl-3 pt-2">3. User Content & Intellectual Property</h2>
        <p>
          You retain 100% full ownership of all raw footage, trademarks, audio recordings, product images, and content uploaded to or generated through Bebat Studio. We do not claim ownership of your creative assets.
        </p>

        <h2 class="text-lg font-bold text-white border-l-4 border-sky-500 pl-3 pt-2">4. Compliance with Third-Party Platform Policies</h2>
        <p>
          When utilizing our automated publishing features, you agree to strictly comply with all third-party developer policies and community standards, including but not limited to:
        </p>
        <ul class="list-disc pl-5 space-y-1">
          <li><strong>TikTok Community Guidelines</strong> and <strong>TikTok Terms of Service</strong>.</li>
          <li><strong>YouTube Community Guidelines</strong> and <strong>Google Terms of Service</strong>.</li>
          <li><strong>Meta Platform Terms</strong> and <strong>Facebook Community Standards</strong>.</li>
        </ul>

        <h2 class="text-lg font-bold text-white border-l-4 border-sky-500 pl-3 pt-2">5. Contact Information</h2>
        <p>
          For legal inquiries or questions regarding these Terms, contact:<br />
          <strong>BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.</strong><br />
          Email: <a href="mailto:support@bebat.vn" class="text-sky-400 underline">support@bebat.vn</a> | Legal: <a href="mailto:legal@bebat.vn" class="text-sky-400 underline">legal@bebat.vn</a><br />
          Hotline: (+84) 353.106.446
        </p>
      </div>

      <!-- VIETNAMESE CONTENT -->
      <div v-else class="mt-8 space-y-6 text-sm text-slate-300 leading-relaxed">
        <h2 class="text-lg font-bold text-white border-l-4 border-sky-500 pl-3 pt-2">1. Chấp thuận điều khoản</h2>
        <p>
          Bằng việc truy cập hoặc sử dụng nền tảng <strong>Bebat Studio</strong>, bạn đồng ý tuân thủ toàn bộ các điều khoản và điều kiện được quy định tại văn bản này.
        </p>

        <h2 class="text-lg font-bold text-white border-l-4 border-sky-500 pl-3 pt-2">2. Quyền sở hữu nội dung</h2>
        <p>
          Khách hàng và nhà sáng tạo giữ trọn vẹn 100% quyền sở hữu bản quyền đối với video, hình ảnh sản phẩm và nội dung được tạo ra trên hệ thống. Chúng tôi không sở hữu hoặc chia sẻ các tư liệu thương mại của bạn cho bất kỳ bên thứ ba nào.
        </p>

        <h2 class="text-lg font-bold text-white border-l-4 border-sky-500 pl-3 pt-2">3. Tuân thủ chính sách nền tảng đối tác</h2>
        <p>
          Người dùng cam kết chỉ xuất bản các video tuân thủ Tiêu chuẩn cộng đồng của TikTok, Shopee, YouTube và Facebook. Nghiêm cấm xuất bản nội dung vi phạm bản quyền hoặc vi phạm pháp luật hiện hành.
        </p>
      </div>

      <!-- FOOTER LINKS -->
      <div class="mt-12 pt-6 border-t border-slate-800 flex flex-wrap justify-between items-center text-xs text-slate-500 gap-4">
        <div class="flex space-x-4">
          <NuxtLink to="/" class="hover:text-sky-400">← Về Bảng Điều Khiển</NuxtLink>
          <NuxtLink to="/privacy" class="hover:text-sky-400">Chính Sách Bảo Mật</NuxtLink>
          <NuxtLink to="/data-deletion" class="hover:text-sky-400">Hướng Dẫn Xóa Dữ Liệu</NuxtLink>
        </div>
        <div>
          © 2026 Bebat Platform Media & Technology Co., Ltd.
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const activeLang = ref<'en' | 'vi'>('en')

useHead({
  title: 'Terms of Service - Bebat Studio Platform',
  meta: [
    { name: 'description', content: 'Terms of Service for Bebat Studio commercial SaaS video platform.' },
    { name: 'tiktok-developers-site-verification', content: 'T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5' }
  ],
  link: [
    { rel: 'icon', type: 'image/png', href: '/icon.png' },
    { rel: 'shortcut icon', href: '/favicon.ico' }
  ]
})
</script>

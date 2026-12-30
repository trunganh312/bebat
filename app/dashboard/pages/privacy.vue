<template>
  <div class="min-h-screen bg-slate-900 text-slate-100 py-12 px-4 sm:px-6 lg:px-8 font-sans">
    <div class="max-w-4xl mx-auto bg-slate-950 border border-slate-800 rounded-2xl p-8 sm:p-12 shadow-2xl">
      <!-- HEADER WITH APP ICON CLEARLY DISPLAYED (MANDATORY REQUIREMENT) -->
      <div class="flex items-center space-x-4 pb-6 border-b border-slate-800">
        <img src="/icon.png" alt="Bebat Studio Official App Icon" class="w-14 h-14 rounded-2xl shadow-lg border border-emerald-500/30 object-cover flex-shrink-0" />
        <div>
          <h1 class="text-2xl sm:text-3xl font-extrabold text-white">Privacy Policy / Chính Sách Bảo Mật</h1>
          <p class="text-xs text-slate-400 mt-1 font-mono">Bebat Studio SaaS Platform • Effective Date: January 1, 2026 • Last Updated: November 2026</p>
        </div>
      </div>

      <!-- LANGUAGE SELECTOR -->
      <div class="mt-6 flex space-x-2 bg-slate-900 p-1.5 rounded-xl border border-slate-800 w-fit">
        <button
          @click="activeLang = 'en'"
          class="px-4 py-1.5 rounded-lg text-xs font-bold transition-all"
          :class="activeLang === 'en' ? 'bg-emerald-500 text-slate-950 shadow' : 'text-slate-400 hover:text-white'"
        >
          English (Official)
        </button>
        <button
          @click="activeLang = 'vi'"
          class="px-4 py-1.5 rounded-lg text-xs font-bold transition-all"
          :class="activeLang === 'vi' ? 'bg-emerald-500 text-slate-950 shadow' : 'text-slate-400 hover:text-white'"
        >
          Tiếng Việt
        </button>
      </div>

      <!-- ENGLISH CONTENT (FOR TIKTOK AUDITORS) -->
      <div v-if="activeLang === 'en'" class="mt-8 space-y-6 text-sm text-slate-300 leading-relaxed">
        <p>
          Welcome to <strong>Bebat Studio</strong> ("we," "our," or "the Platform"), operated by <strong>BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.</strong> We provide commercial software-as-a-service (SaaS) tools for video creators, commercial brands, and e-commerce merchants to automate short-form video creation and multi-platform distribution.
        </p>
        <p>
          We respect your privacy and are committed to protecting personal data collected through your use of our services, including our integrations with third-party developer platforms such as the <strong>TikTok Content Posting API, TikTok Login Kit, YouTube Data API, and Meta Graph API</strong>.
        </p>

        <div class="p-4 bg-emerald-950/40 border border-emerald-500/40 rounded-xl text-emerald-300">
          <h4 class="font-bold text-sm mb-1">🛡️ Commitment to Third-Party Platform Policies</h4>
          <p class="text-xs text-emerald-200/90 m-0">
            Bebat Studio strictly complies with the TikTok Developer Terms of Service, Meta Platform Terms, and Google API Services User Data Policy. We <strong>NEVER sell</strong> user data, we do not use your data for unauthorized tracking or surveillance, and we only access the minimal permissions necessary to publish and schedule your approved video content.
          </p>
        </div>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">1. Identity of the Data Controller</h2>
        <p>
          <strong>Data Controller:</strong> BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.<br />
          <strong>Registration / Headquarters:</strong> Industrial Craft Zone, Vietnam.<br />
          <strong>Data Protection & Compliance Email:</strong> <a href="mailto:privacy@bebat.vn" class="text-emerald-400 underline">privacy@bebat.vn</a> | Support: <a href="mailto:support@bebat.vn" class="text-emerald-400 underline">support@bebat.vn</a><br />
          <strong>Official Website:</strong> <a href="/" class="text-emerald-400 underline">Bebat Studio Homepage</a>
        </p>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">2. Information We Collect Through TikTok API</h2>
        <p>When you explicitly authorize our application to connect with your TikTok account via OAuth 2.0, we may collect and process:</p>
        <ul class="list-disc pl-5 space-y-1">
          <li><strong>TikTok Profile Identifiers:</strong> Your public Open ID, TikTok username / display name, and avatar URL to identify your connected channel inside your tenant workspace.</li>
          <li><strong>OAuth Access and Refresh Tokens:</strong> Securely encrypted authorization tokens granting permission to upload videos to your TikTok account on your behalf. We NEVER see, ask for, or store your personal TikTok password.</li>
          <li><strong>Video Upload & Publishing Metadata:</strong> Video file titles, captions, product anchor IDs (TikTok Shop catalog item identifiers), publish status (Draft / Scheduled / Published), and publish error codes.</li>
        </ul>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">3. How We Use Your Data</h2>
        <p>We process your data exclusively for legitimate commercial SaaS functionality authorized by you:</p>
        <ul class="list-disc pl-5 space-y-1">
          <li>To initiate video uploads and finalize video posts (Direct Post) to your authorized TikTok account.</li>
          <li>To attach approved TikTok Shop product tags (Product Anchor) to your promotional videos as configured in your dashboard.</li>
          <li>To execute platform-native scheduled video publishing based on your chosen publication schedule.</li>
          <li>To query publishing task status (Processing, Completed, or Failed) and display delivery analytics inside your dashboard.</li>
        </ul>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">4. Data Sharing & Third-Party Disclosure</h2>
        <p>
          We strictly limit data sharing. We <strong>DO NOT SELL, LEASE, OR TRADE</strong> any user data or TikTok account details to third parties, data brokers, or advertisers. We only transmit data to:
        </p>
        <ul class="list-disc pl-5 space-y-1">
          <li><strong>Official API Endpoints:</strong> Directly communicating over encrypted HTTPS (TLS 1.3) with official TikTok API endpoints (e.g., <code>open.tiktokapis.com</code>).</li>
          <li><strong>Cloud Infrastructure Providers:</strong> Secure database and storage hosting providers bound by strict confidentiality and data protection agreements.</li>
        </ul>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">5. Data Security & Storage</h2>
        <p>
          All sensitive credentials, including OAuth access tokens and refresh tokens, are stored using industry-standard AES-256 encryption at rest. All network communications are transmitted exclusively over encrypted HTTPS/TLS 1.3 protocols. Access to production databases is strictly restricted to authorized engineering personnel using multi-factor authentication.
        </p>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">6. User Data Deletion Instructions</h2>
        <p>You may request full deletion of your user data through either of the following methods:</p>
        <ul class="list-disc pl-5 space-y-1">
          <li><strong>Method 1 (Revoke via TikTok App):</strong> Open your TikTok mobile app > Go to <em>Profile</em> > Tap <em>Menu (☰)</em> > <em>Settings and privacy</em> > <em>Security</em> > <em>Manage app permissions</em> > Select <strong>Bebat Studio</strong> > Tap <strong>Remove Access</strong>.</li>
          <li><strong>Method 2 (Request Server Deletion):</strong> Send an email from your registered account to <a href="mailto:privacy@bebat.vn" class="text-emerald-400 underline">privacy@bebat.vn</a> with the subject line <em>"Data Deletion Request - [Your TikTok Username]"</em>, or visit our dedicated <NuxtLink to="/data-deletion" class="text-emerald-400 underline">Data Deletion Instructions Page</NuxtLink>. All records will be permanently erased within 24–48 hours.</li>
        </ul>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">7. Contact Information</h2>
        <p>
          For compliance questions or data inquiries, contact our Data Protection Team at:<br />
          <strong>BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.</strong><br />
          Email: <a href="mailto:privacy@bebat.vn" class="text-emerald-400 underline">privacy@bebat.vn</a> | Support: <a href="mailto:support@bebat.vn" class="text-emerald-400 underline">support@bebat.vn</a><br />
          Hotline: (+84) 353.106.446
        </p>
      </div>

      <!-- VIETNAMESE CONTENT -->
      <div v-else class="mt-8 space-y-6 text-sm text-slate-300 leading-relaxed">
        <p>
          Chào mừng bạn đến với <strong>Bebat Studio</strong>, giải pháp phần mềm dạng dịch vụ (SaaS) phục vụ các nhà sáng tạo nội dung, doanh nghiệp và nhà bán hàng thương mại điện tử tự động hóa quy trình sản xuất và xuất bản video ngắn đa kênh.
        </p>
        <p>
          Chúng tôi cam kết bảo vệ dữ liệu cá nhân của người dùng khi sử dụng các tính năng tích hợp với các nền tảng đối tác, bao gồm <strong>TikTok Content Posting API, TikTok Login Kit, YouTube Data API và Meta Graph API</strong>.
        </p>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">1. Đơn vị kiểm soát dữ liệu</h2>
        <p>
          <strong>CÔNG TY TNHH CÔNG NGHỆ & TRUYỀN THÔNG BEBAT PLATFORM</strong><br />
          Email: <a href="mailto:privacy@bebat.vn" class="text-emerald-400 underline">privacy@bebat.vn</a> | Hotline: (+84) 353.106.446
        </p>

        <h2 class="text-lg font-bold text-white border-l-4 border-emerald-500 pl-3 pt-2">2. Dữ liệu thu thập & Cam kết bảo mật</h2>
        <p>
          Hệ thống chỉ thu thập Open ID, tên hiển thị và OAuth token để đăng tải video theo đúng ủy quyền và lịch trình của bạn. Chúng tôi <strong>tuyệt đối KHÔNG</strong> lưu mật khẩu, KHÔNG bán dữ liệu cho bất kỳ bên thứ ba nào. Bạn có thể thu hồi quyền trong TikTok App bất cứ lúc nào hoặc yêu cầu xóa dữ liệu qua email <a href="mailto:privacy@bebat.vn" class="text-emerald-400 underline">privacy@bebat.vn</a>.
        </p>
      </div>

      <!-- FOOTER LINKS -->
      <div class="mt-12 pt-6 border-t border-slate-800 flex flex-wrap justify-between items-center text-xs text-slate-500 gap-4">
        <div class="flex space-x-4">
          <NuxtLink to="/" class="hover:text-emerald-400">← Về Bảng Điều Khiển</NuxtLink>
          <NuxtLink to="/terms" class="hover:text-emerald-400">Điều Khoản Dịch Vụ</NuxtLink>
          <NuxtLink to="/data-deletion" class="hover:text-emerald-400">Hướng Dẫn Xóa Dữ Liệu</NuxtLink>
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
  title: 'Privacy Policy - Bebat Studio Platform',
  meta: [
    { name: 'description', content: 'Comprehensive Privacy Policy for Bebat Studio SaaS Platform detailing TikTok API data handling and GDPR/CCPA compliance.' },
    { name: 'tiktok-developers-site-verification', content: 'T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5' }
  ],
  link: [
    { rel: 'icon', type: 'image/png', href: '/icon.png' },
    { rel: 'shortcut icon', href: '/favicon.ico' }
  ]
})
</script>

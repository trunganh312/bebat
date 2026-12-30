<template>
  <div class="space-y-6 max-w-7xl mx-auto pb-12">
    <!-- HEADER -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-5">
      <div>
        <div class="flex items-center space-x-3">
          <span class="p-2.5 bg-gradient-to-tr from-purple-600 to-indigo-500 rounded-2xl text-2xl shadow-lg shadow-purple-500/20">
            📋
          </span>
          <div>
            <h2 class="text-xl font-black text-white tracking-tight flex items-center space-x-2">
              <span>Trung Tâm Quản Lý Tác Vụ (Task Hub)</span>
              <span class="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-purple-500/20 text-purple-300 border border-purple-500/30">
                All-in-One
              </span>
            </h2>
            <p class="text-xs text-slate-400 mt-0.5">
              Theo dõi, lọc và điều phối toàn bộ tác vụ Xưởng Cắt Trộn AI, Render đơn lẻ & Lịch Đăng Đa Kênh.
            </p>
          </div>
        </div>
      </div>

      <div class="flex items-center space-x-2.5 shrink-0">
        <button
          type="button"
          @click="refreshAll"
          :disabled="isLoading"
          class="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-bold rounded-xl border border-slate-700 transition-all flex items-center space-x-1.5 cursor-pointer disabled:opacity-50"
        >
          <span :class="{ 'animate-spin': isLoading }">🔄</span>
          <span>Làm Mới</span>
        </button>
        <button
          v-if="jobList.length > 0"
          type="button"
          @click="clearAllJobs"
          class="px-3 py-2 bg-slate-800/80 hover:bg-rose-500/20 text-slate-300 hover:text-rose-200 text-xs font-semibold rounded-xl border border-slate-700 hover:border-rose-500/30 transition-all flex items-center space-x-1.5 cursor-pointer"
          title="Dọn sạch danh sách Render đơn đã hoàn thành/hủy"
        >
          <span>🗑️</span>
          <span>Dọn Render Đơn</span>
        </button>
        <button
          type="button"
          @click="cleanStuckTasks"
          class="px-3.5 py-2 bg-rose-500/10 hover:bg-rose-500/20 text-rose-300 border border-rose-500/30 text-xs font-bold rounded-xl transition-all flex items-center space-x-1.5 cursor-pointer"
          title="Dọn dẹp các task bị kẹt hoặc lỗi gián đoạn"
        >
          <span>🧹</span>
          <span>Dọn Task Kẹt</span>
        </button>
      </div>
    </div>

    <!-- METRICS CARDS -->
    <div class="grid grid-cols-2 sm:grid-cols-5 gap-3">
      <div class="bg-slate-950/80 border border-slate-800 p-4 rounded-xl">
        <div class="flex items-center justify-between text-slate-400 text-xs font-medium">
          <span>Tổng Tác Vụ</span>
          <span>📦</span>
        </div>
        <div class="text-2xl font-black text-white mt-2">{{ totalTasksCount }}</div>
        <p class="text-[10px] text-slate-500 mt-1">Flow, Job & Đăng kênh</p>
      </div>

      <div class="bg-slate-950/80 border border-blue-500/30 p-4 rounded-xl">
        <div class="flex items-center justify-between text-blue-400 text-xs font-medium">
          <span>Đang Chạy / Xử Lý</span>
          <span>⏳</span>
        </div>
        <div class="text-2xl font-black text-blue-300 mt-2">{{ runningTasksCount }}</div>
        <p class="text-[10px] text-blue-400/70 mt-1">Render hoặc Xuất bản</p>
      </div>

      <div class="bg-slate-950/80 border border-purple-500/30 p-4 rounded-xl">
        <div class="flex items-center justify-between text-purple-400 text-xs font-medium">
          <span>Hẹn Giờ Lên Sóng</span>
          <span>⏰</span>
        </div>
        <div class="text-2xl font-black text-purple-300 mt-2">{{ scheduledTasksCount }}</div>
        <p class="text-[10px] text-purple-400/70 mt-1">Chờ đến giờ phát sóng</p>
      </div>

      <div class="bg-slate-950/80 border border-emerald-500/30 p-4 rounded-xl">
        <div class="flex items-center justify-between text-emerald-400 text-xs font-medium">
          <span>Đã Hoàn Thành</span>
          <span>✅</span>
        </div>
        <div class="text-2xl font-black text-emerald-300 mt-2">{{ completedTasksCount }}</div>
        <p class="text-[10px] text-emerald-400/70 mt-1">Video đã ra lò / lên kênh</p>
      </div>

      <div class="bg-slate-950/80 border border-rose-500/30 p-4 rounded-xl col-span-2 sm:col-span-1">
        <div class="flex items-center justify-between text-rose-400 text-xs font-medium">
          <span>Cần Chú Ý</span>
          <span>⚠️</span>
        </div>
        <div class="text-2xl font-black text-rose-300 mt-2">{{ attentionTasksCount }}</div>
        <p class="text-[10px] text-rose-400/70 mt-1">Bị kẹt hoặc báo lỗi</p>
      </div>
    </div>

    <!-- BỘ LỌC ĐA NĂNG (FILTER TOOLBAR) -->
    <div class="bg-slate-950/90 border border-slate-800 p-4 rounded-2xl space-y-3 shadow-lg">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <!-- Ô TÌM KIẾM -->
        <div class="relative flex-1">
          <span class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500 text-sm">🔍</span>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Tìm theo tiêu đề video, tên flow, chủ đề kịch bản, hashtag..."
            class="w-full bg-slate-900 border border-slate-700/80 rounded-xl pl-9 pr-3 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 transition-all"
          />
          <button
            v-if="searchQuery"
            @click="searchQuery = ''"
            class="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-white text-xs"
          >
            ✕
          </button>
        </div>

        <!-- LỌC THEO LOẠI TÁC VỤ (TABS) -->
        <div class="flex items-center bg-slate-900 p-1 rounded-xl border border-slate-800 shrink-0 overflow-x-auto max-w-full">
          <button
            type="button"
            @click="taskTypeFilter = 'ALL'"
            class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer whitespace-nowrap"
            :class="taskTypeFilter === 'ALL' ? 'bg-purple-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'"
          >
            Tất Cả ({{ totalTasksCount }})
          </button>
          <button
            type="button"
            @click="taskTypeFilter = 'FLOW'"
            class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer flex items-center space-x-1 whitespace-nowrap"
            :class="taskTypeFilter === 'FLOW' ? 'bg-purple-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'"
          >
            <span>🤖</span>
            <span>AI Tự Làm ({{ flowList.length }})</span>
          </button>
          <button
            type="button"
            @click="taskTypeFilter = 'JOB'"
            class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer flex items-center space-x-1 whitespace-nowrap"
            :class="taskTypeFilter === 'JOB' ? 'bg-purple-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'"
          >
            <span>⚡</span>
            <span>Render Đơn ({{ jobList.length }})</span>
          </button>
          <button
            type="button"
            @click="taskTypeFilter = 'PUBLISH'"
            class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer flex items-center space-x-1 whitespace-nowrap"
            :class="taskTypeFilter === 'PUBLISH' ? 'bg-purple-600 text-white shadow-sm' : 'text-slate-400 hover:text-white'"
          >
            <span>📡</span>
            <span>Đăng Đa Kênh ({{ publishingList.length }})</span>
          </button>
        </div>
      </div>

      <!-- HÀNG BỘ LỌC TRẠNG THÁI & NỀN TẢNG -->
      <div class="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-900 text-xs">
        <span class="text-slate-500 text-[11px] font-bold uppercase tracking-wider">Trạng thái:</span>
        <button
          v-for="st in statusOptions"
          :key="st.key"
          type="button"
          @click="statusFilter = st.key"
          class="px-2.5 py-1 rounded-lg border text-[11px] font-semibold transition-all cursor-pointer"
          :class="statusFilter === st.key
            ? 'bg-purple-500/20 text-purple-200 border-purple-500/50 font-bold'
            : 'bg-slate-900/60 text-slate-400 border-slate-800 hover:border-slate-700 hover:text-slate-200'"
        >
          <span>{{ st.icon }}</span>
          <span class="ml-1">{{ st.label }}</span>
        </button>

        <span class="text-slate-700 mx-1">|</span>

        <span class="text-slate-500 text-[11px] font-bold uppercase tracking-wider">Kênh:</span>
        <button
          v-for="pl in platformOptions"
          :key="pl.key"
          type="button"
          @click="platformFilter = pl.key"
          class="px-2 py-1 rounded-lg border text-[11px] font-semibold transition-all cursor-pointer"
          :class="platformFilter === pl.key
            ? 'bg-purple-500/20 text-purple-200 border-purple-500/50 font-bold'
            : 'bg-slate-900/60 text-slate-400 border-slate-800 hover:border-slate-700 hover:text-slate-200'"
        >
          <span>{{ pl.icon }}</span>
          <span class="ml-1">{{ pl.label }}</span>
        </button>
      </div>
    </div>

    <!-- DANH SÁCH TÁC VỤ HỢP NHẤT -->
    <div class="space-y-3">
      <!-- EMPTY STATE -->
      <div
        v-if="filteredCombinedTasks.length === 0"
        class="py-16 text-center text-slate-500 bg-slate-950/60 border border-slate-800 rounded-2xl space-y-2"
      >
        <span class="text-4xl block">🔍</span>
        <p class="text-sm font-semibold text-slate-400">Không tìm thấy tác vụ nào phù hợp với bộ lọc!</p>
        <p class="text-xs text-slate-500">Hãy thử đổi từ khóa tìm kiếm hoặc chọn "Tất Cả" ở thanh lọc bên trên.</p>
      </div>

      <!-- TASK CARDS -->
      <div
        v-for="item in filteredCombinedTasks"
        :key="item.uniqueKey"
        class="p-4 bg-slate-950/80 border rounded-2xl transition-all space-y-3 text-xs"
        :class="[
          item.isAttention ? 'border-amber-500/40 bg-amber-950/10' :
          item.statusType === 'RUNNING' ? 'border-blue-500/30' :
          item.statusType === 'SCHEDULED' ? 'border-purple-500/30' :
          'border-slate-800 hover:border-slate-700'
        ]"
      >
        <!-- DÒNG TIÊU ĐỀ & TRẠNG THÁI -->
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-2.5">
          <div class="flex items-start sm:items-center space-x-3 min-w-0">
            <span class="text-xl shrink-0 p-2 rounded-xl bg-slate-900 border border-slate-800">
              {{ item.type === 'FLOW' ? '🤖' : item.type === 'JOB' ? '🎬' : '📡' }}
            </span>
            <div class="min-w-0">
              <div class="flex items-center space-x-2">
                <span
                  class="text-[10px] font-bold px-1.5 py-0.5 rounded uppercase"
                  :class="[
                    item.type === 'FLOW' ? 'bg-indigo-500/20 text-indigo-300' :
                    item.type === 'JOB' ? 'bg-amber-500/20 text-amber-300' :
                    'bg-teal-500/20 text-teal-300'
                  ]"
                >
                  {{ item.type === 'FLOW' ? 'AI Tự Làm Video' : item.type === 'JOB' ? 'Render Đơn' : 'Xuất Bản Đa Kênh' }}
                </span>
                <h4 class="font-bold text-white text-sm truncate max-w-[420px]">{{ item.title }}</h4>
              </div>
              <p class="text-[11px] text-slate-400 line-clamp-1 mt-0.5">{{ item.subtitle }}</p>
            </div>
          </div>

          <!-- BADGES & ACTIONS -->
          <div class="flex items-center space-x-2 shrink-0 flex-wrap gap-y-1">
            <!-- BADGE TRẠNG THÁI -->
            <span
              class="px-2.5 py-1 rounded-lg text-[10px] font-bold whitespace-nowrap inline-flex items-center space-x-1"
              :class="item.badgeClass"
            >
              <span>{{ item.statusIcon }}</span>
              <span>{{ item.statusText }}</span>
            </span>

            <!-- 1. ACTION DÀNH CHO FLOW -->
            <template v-if="item.type === 'FLOW'">
              <!-- Nút Chạy tiếp nếu chưa đủ số lượng mục tiêu -->
              <button
                v-if="item.raw.created_videos_count < item.raw.video_count"
                type="button"
                @click="resumeFlow(item.raw)"
                class="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-[11px] font-bold flex items-center space-x-1 cursor-pointer transition-all shadow-md shadow-emerald-600/20"
                :title="`Kích hoạt chạy bù ${item.raw.video_count - item.raw.created_videos_count} video còn lại`"
              >
                <span>▶️</span>
                <span>Chạy Tiếp {{ item.raw.video_count - item.raw.created_videos_count }} Video (#{{ item.raw.created_videos_count + 1 }})</span>
              </button>

              <button
                v-if="item.raw.status === 'RENDERING' || item.raw.status === 'CRAWLING'"
                type="button"
                @click="stopFlow(item.raw)"
                class="px-2 py-1 bg-amber-600/20 hover:bg-amber-600/30 text-amber-200 border border-amber-500/30 rounded-lg text-[11px] font-semibold cursor-pointer transition-all"
                title="Dừng và chốt số lượng video hiện có"
              >
                <span>⏹️ Dừng</span>
              </button>

              <button
                type="button"
                @click="openTaskLog(item)"
                class="px-2 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-[11px] font-semibold cursor-pointer transition-all flex items-center space-x-1"
                title="Xem toàn bộ nhật ký và tiến trình thực thi Flow"
              >
                <span>📜</span>
                <span>Log</span>
              </button>

              <button
                type="button"
                @click="deleteFlowItem(item.raw)"
                class="p-1 text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 rounded-lg cursor-pointer transition-all"
                title="Xóa Flow này"
              >
                🗑️
              </button>
            </template>

            <!-- 2. ACTION DÀNH CHO JOB (RENDER ĐƠN) -->
            <template v-else-if="item.type === 'JOB'">
              <!-- Video thành phẩm hoàn thành -->
              <template v-if="item.raw.status === 'COMPLETED' && (item.raw.result_data?.file || item.raw.result_data?.file_url)">
                <button
                  type="button"
                  @click="previewJobVideo(item.raw)"
                  class="px-2.5 py-1 bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/40 font-bold rounded-lg text-[11px] transition-all cursor-pointer"
                >
                  ▶️ Xem Video
                </button>
                <button
                  type="button"
                  @click="copyCaption(item.raw.result_data.caption || getDefaultCaption(item.raw.result_data.title || item.raw.title))"
                  class="px-2 py-1 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 font-bold rounded-lg text-[11px] transition-all cursor-pointer"
                  title="Sao chép Caption & Hashtags"
                >
                  📋 Copy
                </button>
                <a
                  :href="formatVideoUrl(item.raw.result_data.file_url || item.raw.result_data.file)"
                  download
                  target="_blank"
                  class="px-2 py-1 bg-slate-800 hover:bg-slate-700 text-white font-bold rounded-lg text-[11px] transition-all cursor-pointer"
                >
                  ⬇️ Tải
                </a>
              </template>

              <!-- Khi đang chạy hoặc chờ -->
              <button
                v-if="item.raw.status === 'PROCESSING' || item.raw.status === 'PENDING'"
                type="button"
                @click="cancelJob(item.raw)"
                class="px-2.5 py-1 bg-slate-800 hover:bg-rose-500/20 text-slate-400 hover:text-rose-300 border border-slate-700 text-[11px] font-bold rounded-lg transition-all cursor-pointer"
                title="Hủy bỏ công việc này"
              >
                ✕ Hủy
              </button>

              <!-- Khi thất bại -->
              <button
                v-if="item.raw.status === 'FAILED'"
                type="button"
                @click="retryJob(item.raw)"
                class="px-2.5 py-1 bg-teal-500 hover:bg-teal-400 text-slate-950 font-bold rounded-lg text-[11px] transition-all cursor-pointer"
                title="Khởi động lại tác vụ này"
              >
                🔄 Thử Lại
              </button>

              <!-- Nút xem Log Job -->
              <button
                type="button"
                @click="openTaskLog(item)"
                class="px-2 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-[11px] font-semibold cursor-pointer transition-all flex items-center space-x-1"
                title="Xem thông số cấu hình và nhật ký Render chi tiết"
              >
                <span>📜</span>
                <span>Log</span>
              </button>

              <button
                type="button"
                @click="deleteJob(item.raw)"
                class="p-1 text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 rounded-lg cursor-pointer transition-all"
                title="Xóa công việc này"
              >
                🗑️
              </button>
            </template>

            <!-- 3. ACTION DÀNH CHO PUBLISHING TASK -->
            <template v-else>
              <!-- Khi task đã được tải lên và lên lịch trực tiếp trên máy chủ TikTok -->
              <span
                v-if="item.raw.platform_results?.TIKTOK?.is_scheduled_on_platform"
                class="px-2 py-1 bg-teal-500/10 text-teal-300 border border-teal-500/30 rounded-lg text-[11px] font-semibold whitespace-nowrap inline-flex items-center space-x-1"
                title="Video đã được tải lên và lưu lịch phát sóng tự động trên máy chủ TikTok Studio"
              >
                <span>☁️</span>
                <span>Đã lưu trên TikTok Studio</span>
              </span>

              <button
                v-else-if="item.raw.status === 'SCHEDULED'"
                type="button"
                @click="triggerPublishNow(item.raw)"
                class="px-2 py-1 bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/30 rounded-lg text-[11px] font-bold cursor-pointer transition-all whitespace-nowrap"
                title="Đăng ngay lập tức không cần đợi đến giờ"
              >
                🚀 Đăng Ngay
              </button>

              <button
                v-if="item.raw.status === 'SCHEDULED'"
                type="button"
                @click="cancelPublishSchedule(item.raw)"
                class="px-2 py-1 bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/30 rounded-lg text-[11px] font-bold cursor-pointer transition-all whitespace-nowrap"
                title="Hủy lịch hẹn giờ này"
              >
                ✕ Hủy
              </button>

              <!-- Nút xem Log Publish -->
              <button
                type="button"
                @click="openTaskLog(item)"
                class="px-2 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-[11px] font-semibold cursor-pointer transition-all flex items-center space-x-1"
                title="Xem nhật ký xuất bản và chi tiết phản hồi từng kênh"
              >
                <span>📜</span>
                <span>Log</span>
              </button>

              <button
                type="button"
                @click="deletePublishTask(item.raw)"
                class="p-1 text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 rounded-lg cursor-pointer transition-all"
                title="Xóa nhiệm vụ này khỏi danh sách"
              >
                🗑️
              </button>
            </template>

            <span class="text-[10px] text-slate-500 font-mono whitespace-nowrap">{{ item.timeDisplay }}</span>
          </div>
        </div>

        <!-- CHI TIẾT PHỤ: TIẾN ĐỘ FLOW HOẶC TIẾN ĐỘ JOB HOẶC KẾT QUẢ ĐA KÊNH -->

        <!-- A. FLOW PROGRESS -->
        <div v-if="item.type === 'FLOW'" class="pt-2 border-t border-slate-900/80 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-400">
          <div class="flex items-center space-x-4">
            <span>🎯 Đã tạo: <strong class="text-emerald-400">{{ item.raw.created_videos_count }}/{{ item.raw.video_count }}</strong> video</span>
            <span>⏱️ Độ dài: <strong>{{ item.raw.duration_per_video }}s</strong></span>
            <span>🔀 Cắt trộn: <strong>{{ item.raw.sources_per_video || 3 }} clip</strong>/video</span>
            <span>🎙️ Giọng: <strong>{{ item.raw.voice }}</strong></span>
          </div>
          <div class="w-36 bg-slate-800 rounded-full h-1.5 overflow-hidden">
            <div
              class="h-full bg-gradient-to-r from-emerald-500 to-teal-400 rounded-full transition-all"
              :style="{ width: `${Math.round((item.raw.created_videos_count / (item.raw.video_count || 1)) * 100)}%` }"
            ></div>
          </div>
        </div>

        <!-- B. JOB PROGRESS & DETAIL -->
        <div v-else-if="item.type === 'JOB'" class="pt-2 border-t border-slate-900/80 space-y-2">
          <!-- Thanh tiến độ Job -->
          <div class="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
            <div
              class="h-full rounded-full transition-all duration-500 ease-out"
              :class="item.raw.status === 'FAILED' ? 'bg-rose-500' : 'bg-gradient-to-r from-teal-500 to-emerald-400'"
              :style="{ width: `${Math.max(item.raw.progress || 0, 5)}%` }"
            ></div>
          </div>

          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-[11px]">
            <p class="text-slate-400 font-medium">
              <span v-if="item.raw.status === 'PROCESSING'" class="inline-block animate-spin mr-1">⏳</span>
              <span>{{ item.raw.progress_message || 'Đang xử lý...' }}</span>
            </p>

            <div class="flex items-center space-x-2 text-[10px] text-slate-500">
              <span v-if="item.raw.params?.remix_mode" class="px-1.5 py-0.5 rounded bg-slate-900 border border-slate-800">
                Mode: {{ item.raw.params.remix_mode === 'shuffle' ? 'Trộn ngẫu nhiên' : 'AI Ghép' }}
              </span>
              <span v-if="item.raw.params?.target_seconds" class="px-1.5 py-0.5 rounded bg-slate-900 border border-slate-800">
                {{ item.raw.params.target_seconds }}s
              </span>
            </div>
          </div>

          <!-- Báo lỗi chi tiết nếu FAILED -->
          <div v-if="item.raw.status === 'FAILED' && item.raw.error_message" class="p-2 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-300 text-[11px] flex items-center space-x-1.5">
            <span>⚠️</span>
            <span>{{ item.raw.error_message }}</span>
          </div>
        </div>

        <!-- C. PUBLISH CHANNELS RESULTS -->
        <div v-else class="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-2 border-t border-slate-900/80">
          <!-- TikTok -->
          <div class="p-2 bg-slate-900/70 rounded-lg border border-slate-800/80 flex items-center justify-between text-[11px]">
            <div class="flex items-center space-x-1.5 truncate">
              <span>🎵</span>
              <span class="text-pink-300 font-semibold truncate">TikTok Shop</span>
            </div>
            <a
              v-if="item.raw.platform_results?.TIKTOK?.post_url"
              :href="item.raw.platform_results.TIKTOK.post_url"
              target="_blank"
              class="text-[10px] text-teal-400 hover:underline font-bold shrink-0 ml-1"
            >
              Xem ↗
            </a>
            <span v-else class="text-[10px] text-slate-600 shrink-0">Chưa</span>
          </div>

          <!-- Shopee -->
          <div class="p-2 bg-slate-900/70 rounded-lg border border-slate-800/80 flex items-center justify-between text-[11px]">
            <div class="flex items-center space-x-1.5 truncate">
              <span>🧡</span>
              <span class="text-orange-300 font-semibold truncate">Shopee Video</span>
            </div>
            <a
              v-if="item.raw.platform_results?.SHOPEE?.post_url"
              :href="item.raw.platform_results.SHOPEE.post_url"
              target="_blank"
              class="text-[10px] text-teal-400 hover:underline font-bold shrink-0 ml-1"
            >
              Xem ↗
            </a>
            <span v-else class="text-[10px] text-slate-600 shrink-0">Chưa</span>
          </div>

          <!-- Facebook -->
          <div class="p-2 bg-slate-900/70 rounded-lg border border-slate-800/80 flex items-center justify-between text-[11px]">
            <div class="flex items-center space-x-1.5 truncate">
              <span>💙</span>
              <span class="text-blue-300 font-semibold truncate">Facebook Reels</span>
            </div>
            <a
              v-if="item.raw.platform_results?.FACEBOOK?.post_url"
              :href="item.raw.platform_results.FACEBOOK.post_url"
              target="_blank"
              class="text-[10px] text-teal-400 hover:underline font-bold shrink-0 ml-1"
            >
              Xem ↗
            </a>
            <span v-else class="text-[10px] text-slate-600 shrink-0">Chưa</span>
          </div>

          <!-- YouTube -->
          <div class="p-2 bg-slate-900/70 rounded-lg border border-slate-800/80 flex items-center justify-between text-[11px]">
            <div class="flex items-center space-x-1.5 truncate">
              <span>🔴</span>
              <span class="text-rose-300 font-semibold truncate">YouTube Shorts</span>
            </div>
            <a
              v-if="item.raw.platform_results?.YOUTUBE?.post_url"
              :href="item.raw.platform_results.YOUTUBE.post_url"
              target="_blank"
              class="text-[10px] text-teal-400 hover:underline font-bold shrink-0 ml-1"
            >
              Xem ↗
            </a>
            <div v-else-if="item.raw.platform_results?.YOUTUBE?.error" class="flex items-center space-x-1 shrink-0 ml-1">
              <span
                class="text-[9px] text-rose-400 font-bold max-w-[65px] truncate"
                :title="item.raw.platform_results.YOUTUBE.error"
              >
                ⚠️ Lỗi
              </span>
              <button
                type="button"
                @click="retryYoutubeTask(item.raw)"
                class="px-1 text-[9px] bg-rose-500/20 text-rose-300 rounded hover:bg-rose-500/30"
              >
                🔄
              </button>
            </div>
            <span v-else class="text-[10px] text-slate-600 shrink-0">Chưa</span>
          </div>
        </div>
      </div>
    </div>

    <!-- UNIVERSAL TASK LOG MODAL (HỖ TRỢ 100% CẢ FLOW, JOB VÀ PUBLISH) -->
    <div
      v-if="activeLogTask"
      class="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-3 sm:p-4"
      @click.self="activeLogTask = null"
    >
      <div class="bg-slate-900 border border-slate-800 rounded-2xl max-w-3xl w-full p-5 sm:p-6 space-y-4 shadow-2xl flex flex-col max-h-[90vh]">
        <!-- MODAL HEADER -->
        <div class="flex items-start justify-between border-b border-slate-800 pb-3 gap-3">
          <div class="flex items-center space-x-2.5 min-w-0">
            <span class="text-2xl p-2 rounded-xl bg-slate-950 border border-slate-800 shrink-0">
              {{ activeLogTask.type === 'FLOW' ? '🤖' : activeLogTask.type === 'JOB' ? '🎬' : '📡' }}
            </span>
            <div class="min-w-0">
              <div class="flex items-center space-x-2 flex-wrap gap-y-1">
                <span
                  class="text-[10px] font-bold px-2 py-0.5 rounded uppercase"
                  :class="[
                    activeLogTask.type === 'FLOW' ? 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30' :
                    activeLogTask.type === 'JOB' ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30' :
                    'bg-teal-500/20 text-teal-300 border border-teal-500/30'
                  ]"
                >
                  {{ activeLogTask.type === 'FLOW' ? 'AI Tự Làm Video' : activeLogTask.type === 'JOB' ? 'Render Đơn' : 'Xuất Bản Đa Kênh' }}
                </span>
                <span class="px-2 py-0.5 rounded text-[10px] font-bold inline-flex items-center space-x-1" :class="activeLogTask.badgeClass">
                  <span>{{ activeLogTask.statusIcon }}</span>
                  <span>{{ activeLogTask.statusText }}</span>
                </span>
              </div>
              <h3 class="font-bold text-white text-sm sm:text-base truncate mt-1">
                {{ activeLogTask.title }}
              </h3>
            </div>
          </div>

          <div class="flex items-center space-x-2 shrink-0">
            <button
              type="button"
              @click="copyTaskLog(activeLogTask)"
              class="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl text-xs font-semibold flex items-center space-x-1 transition-all cursor-pointer shadow-sm"
              title="Sao chép toàn bộ nội dung nhật ký"
            >
              <span>📋</span>
              <span class="hidden sm:inline">Sao Chép Log</span>
            </button>
            <button
              type="button"
              @click="activeLogTask = null"
              class="w-8 h-8 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white flex items-center justify-center text-sm font-bold transition-all cursor-pointer"
            >
              ✕
            </button>
          </div>
        </div>

        <!-- THÔNG TIN TÓM TẮT TÁC VỤ (METADATA) -->
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 bg-slate-950/70 p-3 rounded-xl border border-slate-800/80 text-[11px]">
          <div>
            <span class="text-slate-500 block">Mã Tác Vụ:</span>
            <span class="font-mono text-slate-300 font-bold truncate block" :title="String(activeLogTask.raw.id)">
              #{{ String(activeLogTask.raw.id).slice(0, 12) }}...
            </span>
          </div>
          <div>
            <span class="text-slate-500 block">Thời Gian Tạo:</span>
            <span class="text-slate-300 font-medium">{{ activeLogTask.timeDisplay || 'Vừa xong' }}</span>
          </div>
          <div>
            <span class="text-slate-500 block">Trạng Thái:</span>
            <span class="font-bold text-slate-200">{{ activeLogTask.statusText }}</span>
          </div>
          <div>
            <span class="text-slate-500 block">Phân Loại:</span>
            <span class="text-slate-300 font-medium">
              {{ activeLogTask.type === 'FLOW' ? 'Tự Động Trộn' : activeLogTask.raw.job_type_display || activeLogTask.raw.job_type || 'Đa Nền Tảng' }}
            </span>
          </div>
        </div>

        <!-- CẢNH BÁO LỖI NẾU CÓ -->
        <div
          v-if="activeLogTask.raw.error_message || activeLogTask.raw.error_log"
          class="p-3 bg-rose-950/40 border border-rose-500/40 rounded-xl text-xs text-rose-300 space-y-1"
        >
          <div class="flex items-center space-x-1.5 font-bold text-rose-400">
            <span>⚠️</span>
            <span>Chi tiết lỗi ghi nhận được:</span>
          </div>
          <p class="font-mono text-[11px] leading-relaxed break-all bg-rose-950/60 p-2 rounded-lg border border-rose-900/50">
            {{ activeLogTask.raw.error_message || activeLogTask.raw.error_log }}
          </p>
        </div>

        <!-- CHI TIẾT THEO TỪNG LOẠI TASK -->

        <!-- 1. NẾU LÀ FLOW: HIỂN THỊ TERMINAL LOG VÀ THÔNG SỐ -->
        <div v-if="activeLogTask.type === 'FLOW'" class="space-y-3 flex-1 flex flex-col min-h-0">
          <div class="flex flex-wrap items-center gap-2 text-[11px] text-slate-300 bg-slate-950/50 p-2.5 rounded-xl border border-slate-800">
            <span>🎯 Tiến độ: <strong class="text-emerald-400">{{ activeLogTask.raw.created_videos_count }}/{{ activeLogTask.raw.video_count }} video</strong></span>
            <span>⏱️ Độ dài: <strong>{{ activeLogTask.raw.duration_per_video }}s</strong></span>
            <span>🔀 Cắt trộn: <strong>{{ activeLogTask.raw.sources_per_video || 3 }} clips</strong></span>
            <span>🎙️ Giọng: <strong>{{ activeLogTask.raw.voice || 'Mặc định' }}</strong></span>
            <span v-if="activeLogTask.raw.crawl_keyword">🔍 Từ khóa: <strong class="text-purple-300">{{ activeLogTask.raw.crawl_keyword }}</strong></span>
          </div>

          <!-- MAC-STYLE TERMINAL LOG -->
          <div class="flex-1 flex flex-col min-h-[260px] bg-slate-950 rounded-xl border border-slate-800 overflow-hidden shadow-inner">
            <div class="flex items-center justify-between px-3 py-2 bg-slate-900/80 border-b border-slate-800 text-[11px]">
              <div class="flex items-center space-x-1.5">
                <span class="w-2.5 h-2.5 rounded-full bg-rose-500/80 inline-block"></span>
                <span class="w-2.5 h-2.5 rounded-full bg-amber-500/80 inline-block"></span>
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-500/80 inline-block"></span>
                <span class="text-slate-400 font-mono font-medium ml-2">flow-engine-console.log</span>
              </div>
              <span class="text-[10px] font-mono" :class="logStale ? 'text-amber-400' : 'text-emerald-400'">{{ logLiveText }}</span>
            </div>
            <div class="task-log-scroll p-3.5 font-mono text-[11px] text-emerald-400/90 whitespace-pre-wrap overflow-y-auto flex-1 leading-relaxed selection:bg-emerald-500/30">
              {{ activeLogTask.raw.log || 'Chưa có nhật ký ghi nhận từ luồng tạo video này.' }}
            </div>
          </div>
        </div>

        <!-- 2. NẾU LÀ JOB: HIỂN THỊ CONSOLE LOG TIMELINE + PARAMS + KẾT QUẢ -->
        <div v-else-if="activeLogTask.type === 'JOB'" class="space-y-3 flex-1 flex flex-col min-h-0">
          <div class="bg-slate-950/60 p-3 rounded-xl border border-slate-800 space-y-2 text-xs">
            <div class="flex items-center justify-between">
              <span class="text-slate-400">Tiến trình thực thi:</span>
              <span class="font-bold text-teal-400">{{ activeLogTask.raw.progress || 0 }}%</span>
            </div>
            <div class="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div
                class="h-full rounded-full transition-all"
                :class="activeLogTask.raw.status === 'FAILED' ? 'bg-rose-500' : 'bg-gradient-to-r from-teal-500 to-emerald-400'"
                :style="{ width: `${Math.max(activeLogTask.raw.progress || 0, 5)}%` }"
              ></div>
            </div>
            <p class="text-[11px] text-slate-300 font-medium flex items-center space-x-1.5">
              <span>📌 Bước hiện tại:</span>
              <strong class="text-white">{{ activeLogTask.raw.progress_message || 'Chưa bắt đầu hoặc đang xếp hàng' }}</strong>
            </p>
          </div>

          <!-- MAC-STYLE TERMINAL LOG DÀNH CHO JOB -->
          <div class="flex-1 flex flex-col min-h-[240px] bg-slate-950 rounded-xl border border-slate-800 overflow-hidden shadow-inner">
            <div class="flex items-center justify-between px-3 py-2 bg-slate-900/80 border-b border-slate-800 text-[11px]">
              <div class="flex items-center space-x-1.5">
                <span class="w-2.5 h-2.5 rounded-full bg-rose-500/80 inline-block"></span>
                <span class="w-2.5 h-2.5 rounded-full bg-amber-500/80 inline-block"></span>
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-500/80 inline-block"></span>
                <span class="text-slate-400 font-mono font-medium ml-2">render-job-audit.log</span>
              </div>
              <span class="text-[10px] font-mono" :class="logStale ? 'text-amber-400' : 'text-emerald-400'">{{ logLiveText }}</span>
            </div>
            <div class="task-log-scroll p-3.5 font-mono text-[11px] text-emerald-400/90 whitespace-pre-wrap overflow-y-auto flex-1 leading-relaxed">
              {{ generateJobLogText(activeLogTask.raw) }}
            </div>
          </div>
        </div>

        <!-- 3. NẾU LÀ PUBLISH: HIỂN THỊ KẾT QUẢ ĐĂNG 4 KÊNH + LOGS CHI TIẾT -->
        <div v-else class="space-y-3 flex-1 flex flex-col min-h-0">
          <!-- BẢNG TRẠNG THÁI CÁC NỀN TẢNG -->
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
            <!-- TikTok -->
            <div class="p-2.5 bg-slate-950/70 border border-slate-800 rounded-xl space-y-1">
              <div class="flex items-center justify-between">
                <span class="font-bold text-pink-300">🎵 TikTok</span>
                <span
                  class="text-[9px] font-bold px-1.5 py-0.5 rounded"
                  :class="activeLogTask.raw.platform_results?.TIKTOK?.post_url ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'"
                >
                  {{ activeLogTask.raw.platform_results?.TIKTOK?.post_url ? 'Thành công' : 'Chưa đăng' }}
                </span>
              </div>
              <a
                v-if="activeLogTask.raw.platform_results?.TIKTOK?.post_url"
                :href="activeLogTask.raw.platform_results.TIKTOK.post_url"
                target="_blank"
                class="text-[10px] text-teal-400 hover:underline block truncate font-medium"
              >
                Xem bài đăng ↗
              </a>
              <span v-else-if="activeLogTask.raw.platform_results?.TIKTOK?.error" class="text-[10px] text-rose-400 block truncate" :title="activeLogTask.raw.platform_results.TIKTOK.error">
                ⚠️ {{ activeLogTask.raw.platform_results.TIKTOK.error }}
              </span>
              <span v-else class="text-[10px] text-slate-600 block">Sẵn sàng chờ lịch</span>
            </div>

            <!-- Shopee -->
            <div class="p-2.5 bg-slate-950/70 border border-slate-800 rounded-xl space-y-1">
              <div class="flex items-center justify-between">
                <span class="font-bold text-orange-300">🧡 Shopee</span>
                <span
                  class="text-[9px] font-bold px-1.5 py-0.5 rounded"
                  :class="activeLogTask.raw.platform_results?.SHOPEE?.post_url ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'"
                >
                  {{ activeLogTask.raw.platform_results?.SHOPEE?.post_url ? 'Thành công' : 'Chưa đăng' }}
                </span>
              </div>
              <a
                v-if="activeLogTask.raw.platform_results?.SHOPEE?.post_url"
                :href="activeLogTask.raw.platform_results.SHOPEE.post_url"
                target="_blank"
                class="text-[10px] text-teal-400 hover:underline block truncate font-medium"
              >
                Xem bài đăng ↗
              </a>
              <span v-else-if="activeLogTask.raw.platform_results?.SHOPEE?.error" class="text-[10px] text-rose-400 block truncate" :title="activeLogTask.raw.platform_results.SHOPEE.error">
                ⚠️ {{ activeLogTask.raw.platform_results.SHOPEE.error }}
              </span>
              <span v-else class="text-[10px] text-slate-600 block">Sẵn sàng chờ lịch</span>
            </div>

            <!-- Facebook -->
            <div class="p-2.5 bg-slate-950/70 border border-slate-800 rounded-xl space-y-1">
              <div class="flex items-center justify-between">
                <span class="font-bold text-blue-300">💙 Facebook</span>
                <span
                  class="text-[9px] font-bold px-1.5 py-0.5 rounded"
                  :class="activeLogTask.raw.platform_results?.FACEBOOK?.post_url ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'"
                >
                  {{ activeLogTask.raw.platform_results?.FACEBOOK?.post_url ? 'Thành công' : 'Chưa đăng' }}
                </span>
              </div>
              <a
                v-if="activeLogTask.raw.platform_results?.FACEBOOK?.post_url"
                :href="activeLogTask.raw.platform_results.FACEBOOK.post_url"
                target="_blank"
                class="text-[10px] text-teal-400 hover:underline block truncate font-medium"
              >
                Xem bài đăng ↗
              </a>
              <span v-else-if="activeLogTask.raw.platform_results?.FACEBOOK?.error" class="text-[10px] text-rose-400 block truncate" :title="activeLogTask.raw.platform_results.FACEBOOK.error">
                ⚠️ {{ activeLogTask.raw.platform_results.FACEBOOK.error }}
              </span>
              <span v-else class="text-[10px] text-slate-600 block">Sẵn sàng chờ lịch</span>
            </div>

            <!-- YouTube -->
            <div class="p-2.5 bg-slate-950/70 border border-slate-800 rounded-xl space-y-1">
              <div class="flex items-center justify-between">
                <span class="font-bold text-rose-300">🔴 YouTube</span>
                <span
                  class="text-[9px] font-bold px-1.5 py-0.5 rounded"
                  :class="activeLogTask.raw.platform_results?.YOUTUBE?.post_url ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-800 text-slate-400'"
                >
                  {{ activeLogTask.raw.platform_results?.YOUTUBE?.post_url ? 'Thành công' : 'Chưa đăng' }}
                </span>
              </div>
              <a
                v-if="activeLogTask.raw.platform_results?.YOUTUBE?.post_url"
                :href="activeLogTask.raw.platform_results.YOUTUBE.post_url"
                target="_blank"
                class="text-[10px] text-teal-400 hover:underline block truncate font-medium"
              >
                Xem bài đăng ↗
              </a>
              <span v-else-if="activeLogTask.raw.platform_results?.YOUTUBE?.error" class="text-[10px] text-rose-400 block truncate" :title="activeLogTask.raw.platform_results.YOUTUBE.error">
                ⚠️ {{ activeLogTask.raw.platform_results.YOUTUBE.error }}
              </span>
              <span v-else class="text-[10px] text-slate-600 block">Sẵn sàng chờ lịch</span>
            </div>
          </div>

          <!-- MAC-STYLE TERMINAL LOG DÀNH CHO PUBLISHING -->
          <div class="flex-1 flex flex-col min-h-[220px] bg-slate-950 rounded-xl border border-slate-800 overflow-hidden shadow-inner">
            <div class="flex items-center justify-between px-3 py-2 bg-slate-900/80 border-b border-slate-800 text-[11px]">
              <div class="flex items-center space-x-1.5">
                <span class="w-2.5 h-2.5 rounded-full bg-rose-500/80 inline-block"></span>
                <span class="w-2.5 h-2.5 rounded-full bg-amber-500/80 inline-block"></span>
                <span class="w-2.5 h-2.5 rounded-full bg-emerald-500/80 inline-block"></span>
                <span class="text-slate-400 font-mono font-medium ml-2">omnichannel-publish.log</span>
              </div>
              <span class="text-[10px] text-slate-500 font-mono">Social Gateway API</span>
            </div>
            <div class="p-3.5 font-mono text-[11px] text-emerald-400/90 whitespace-pre-wrap overflow-y-auto flex-1 leading-relaxed">
              {{ generatePublishLogText(activeLogTask.raw) }}
            </div>
          </div>
        </div>

        <!-- MODAL FOOTER -->
        <div class="flex items-center justify-between pt-2 border-t border-slate-800">
          <div class="text-[11px] text-slate-500">
            <span>Bấm "Sao Chép Log" để gửi cho bộ phận kỹ thuật hỗ trợ nếu gặp sự cố.</span>
          </div>
          <div class="flex items-center space-x-2">
            <button
              v-if="activeLogTask.type === 'FLOW' && activeLogTask.raw.created_videos_count < activeLogTask.raw.video_count"
              type="button"
              @click="resumeFlow(activeLogTask.raw); activeLogTask = null"
              class="px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center space-x-1 shadow-lg shadow-emerald-600/30"
            >
              <span>▶️</span>
              <span>Chạy Nốt {{ activeLogTask.raw.video_count - activeLogTask.raw.created_videos_count }} Video Còn Lại</span>
            </button>
            <button
              type="button"
              @click="copyTaskLog(activeLogTask)"
              class="px-3.5 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center space-x-1"
            >
              <span>📋</span>
              <span>Sao Chép Log</span>
            </button>
            <button
              type="button"
              @click="activeLogTask = null"
              class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-xl text-xs font-bold cursor-pointer transition-all"
            >
              Đóng
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL XEM TRỰC TIẾP VIDEO THÀNH PHẨM (POPUP PHÓNG TO NÉT CĂNG) -->
    <div
      v-if="modalVideo"
      class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md"
      @click.self="modalVideo = null"
    >
      <div class="bg-slate-950 border border-slate-800 rounded-2xl max-w-sm w-full overflow-hidden shadow-2xl relative flex flex-col">
        <div class="p-4 border-b border-slate-800 flex items-center justify-between">
          <div class="truncate mr-2">
            <h4 class="text-sm font-bold text-white truncate">{{ modalVideo.title }}</h4>
            <p class="text-[11px] text-emerald-400 font-medium">
              ⏱️ {{ modalVideo.duration ? modalVideo.duration.toFixed(1) + 's' : '40s' }}
            </p>
          </div>
          <button
            type="button"
            @click="modalVideo = null"
            class="w-8 h-8 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white flex items-center justify-center text-sm font-bold transition-all cursor-pointer"
          >
            ✕
          </button>
        </div>

        <div class="aspect-[9/16] bg-black relative flex items-center justify-center">
          <video
            :src="formatVideoUrl(modalVideo.file_url || modalVideo.file)"
            controls
            preload="metadata"
            playsinline
            autoplay
            class="w-full h-full object-contain"
          ></video>
        </div>

        <div class="p-4 border-t border-slate-800 flex flex-wrap items-center justify-between gap-2">
          <button
            type="button"
            @click="copyCaption(modalVideo.caption || getDefaultCaption(modalVideo.title))"
            class="flex-1 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 font-bold text-center text-xs rounded-xl border border-slate-700 transition-all flex items-center justify-center space-x-1 cursor-pointer"
          >
            <span>📋</span>
            <span>Copy Caption</span>
          </button>
          <a
            :href="formatVideoUrl(modalVideo.file_url || modalVideo.file)"
            download
            target="_blank"
            class="px-4 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-center text-xs rounded-xl shadow-md transition-all flex items-center justify-center space-x-1 cursor-pointer"
          >
            <span>⬇️</span>
            <span>Tải Video</span>
          </a>
          <button
            type="button"
            @click="modalVideo = null"
            class="px-3 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold text-xs rounded-xl transition-all cursor-pointer"
          >
            Đóng
          </button>
        </div>
      </div>
    </div>

    <!-- TOAST NOTIFICATION THAY THẾ TOÀN BỘ POPUP ALERT PHIỀN PHỨC -->
    <transition
      enter-active-class="transform ease-out duration-300 transition"
      enter-from-class="translate-y-2 opacity-0 sm:translate-y-0 sm:translate-x-2"
      enter-to-class="translate-y-0 opacity-100 sm:translate-x-0"
      leave-active-class="transition ease-in duration-200"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div
        v-if="toast.show"
        class="fixed top-5 right-5 z-[9999] flex items-center space-x-3 px-4 py-3 rounded-2xl shadow-2xl border text-xs font-semibold backdrop-blur-md transition-all max-w-md pointer-events-auto"
        :class="[
          toast.type === 'success' ? 'bg-emerald-950/90 border-emerald-500/50 text-emerald-200 shadow-emerald-950/50' :
          toast.type === 'error' ? 'bg-rose-950/90 border-rose-500/50 text-rose-200 shadow-rose-950/50' :
          'bg-slate-900/95 border-purple-500/50 text-slate-100 shadow-purple-950/50'
        ]"
      >
        <span class="text-base shrink-0">
          {{ toast.type === 'success' ? '✅' : toast.type === 'error' ? '⚠️' : 'ℹ️' }}
        </span>
        <span class="flex-1 leading-snug">{{ toast.message }}</span>
        <button
          @click="toast.show = false"
          class="text-slate-400 hover:text-white ml-2 text-sm shrink-0 cursor-pointer p-0.5 rounded hover:bg-slate-800/60"
        >
          ✕
        </button>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useBrandProfile } from '~/composables/useBrandProfile'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase || 'http://localhost:8008'
const { activeProfile } = useBrandProfile()

const getWorkspaceId = () => {
  if (activeProfile.value?.id) return activeProfile.value.id
  if (process.client) return localStorage.getItem('active_workspace_id') || ''
  return ''
}

const getFetchHeaders = () => {
  const wId = getWorkspaceId()
  const headers: Record<string, string> = {}
  if (wId) headers['X-Workspace-Id'] = wId
  return headers
}

const isLoading = ref(false)
const flowList = ref<any[]>([])
const jobList = ref<any[]>([])
const publishingList = ref<any[]>([])
const activeLogTask = ref<any>(null)
const logNow = ref(Date.now())
let logClock: any = null

// giây kể từ lần ghi log gần nhất (task đang chạy); dùng để biết còn chạy hay treo
const logAgeSec = computed(() => {
  const raw = activeLogTask.value?.raw
  if (!raw?.updated_at) return null
  return Math.max(0, Math.round((logNow.value - new Date(raw.updated_at).getTime()) / 1000))
})
const logIsRunning = computed(() => activeLogTask.value?.statusType === 'RUNNING')
const logStale = computed(() => logIsRunning.value && logAgeSec.value !== null && logAgeSec.value > 90)
const logLiveText = computed(() => {
  if (!activeLogTask.value) return ''
  if (!logIsRunning.value) return 'Đã kết thúc'
  if (logAgeSec.value === null) return '● Đang chạy'
  if (logStale.value) return `⚠ Không có log mới ${logAgeSec.value}s — có thể đang render lâu hoặc bị treo`
  return `● Đang chạy • log mới nhất ${logAgeSec.value}s trước`
})

const modalVideo = ref<any>(null)
let pollTimer: any = null

// Hệ thống Toast Notification mượt mà, không chặn tương tác
const toast = ref({
  show: false,
  message: '',
  type: 'info' as 'info' | 'success' | 'error'
})
let toastTimer: any = null

const showToast = (message: string, type: 'info' | 'success' | 'error' = 'info') => {
  toast.value = { show: true, message, type }
  if (toastTimer) clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    toast.value.show = false
  }, 3500)
}

// Bộ lọc
const searchQuery = ref('')
const taskTypeFilter = ref<'ALL' | 'FLOW' | 'JOB' | 'PUBLISH'>('ALL')
const statusFilter = ref<'ALL' | 'RUNNING' | 'SCHEDULED' | 'COMPLETED' | 'ATTENTION'>('ALL')
const platformFilter = ref<'ALL' | 'TIKTOK' | 'SHOPEE' | 'FACEBOOK' | 'YOUTUBE'>('ALL')

const statusOptions = [
  { key: 'ALL', label: 'Tất Cả', icon: '🌐' },
  { key: 'RUNNING', label: 'Đang Chạy', icon: '⏳' },
  { key: 'SCHEDULED', label: 'Hẹn Giờ', icon: '⏰' },
  { key: 'COMPLETED', label: 'Hoàn Thành', icon: '✅' },
  { key: 'ATTENTION', label: 'Cần Chú Ý', icon: '⚠️' }
]

const platformOptions = [
  { key: 'ALL', label: 'Mọi Nền Tảng', icon: '🌐' },
  { key: 'TIKTOK', label: 'TikTok Shop', icon: '🎵' },
  { key: 'SHOPEE', label: 'Shopee Video', icon: '🧡' },
  { key: 'FACEBOOK', label: 'Facebook Reels', icon: '💙' },
  { key: 'YOUTUBE', label: 'YouTube Shorts', icon: '🔴' }
]

const formatTime = (isoString?: string) => {
  if (!isoString) return ''
  try {
    const d = new Date(isoString)
    return d.toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }) + ' ' + d.toLocaleDateString('vi-VN')
  } catch {
    return ''
  }
}

const cleanTitle = (t: string) => {
  if (!t) return ''
  return t.replace(/^\[.*?\]\s*/, '').trim()
}

const formatVideoUrl = (rawPath?: string) => {
  if (!rawPath) return ''
  if (rawPath.startsWith('http')) return rawPath
  return `${apiBase}${rawPath}`
}

const getDefaultCaption = (title?: string) => {
  const p = activeProfile.value
  const shopName = p?.name || 'Shop'
  const cleanTitle = (title || `Video Giới Thiệu ${shopName}`).replace(/^\[.*?\]\s*/, '')
  const usp = p?.usp_highlights ? `\n✨ ${p.usp_highlights}` : ''
  const hotline = p?.hotline ? `\n📞 Hotline/Zalo: ${p.hotline}` : ''
  const cta = p?.default_cta ? `\n🛒 ${p.default_cta}` : `\n🛒 Bấm vào giỏ hàng để mua sắm ngay từ ${shopName}!`
  const hashtags = p?.default_hashtags || '#xuhuong #tiktokshop'

  return `${cleanTitle.toUpperCase()}${usp}${hotline}${cta}\n${hashtags}`
}

const copyCaption = (caption: string) => {
  if (process.client && navigator.clipboard) {
    navigator.clipboard.writeText(caption)
    showToast('📋 Đã sao chép nội dung kịch bản & caption vào bộ nhớ tạm!', 'success')
  }
}

// Trình tạo Log chi tiết đa năng cho Job và Publish
const generateJobLogText = (job: any) => {
  if (!job) return 'Không có dữ liệu Job.'
  const lines: string[] = []
  lines.push(`[${job.created_at || new Date().toISOString()}] [INIT] Khởi tạo hàng đợi Job #${job.id}`)
  lines.push(`[SYSTEM] Loại tác vụ: ${job.job_type_display || job.job_type}`)
  lines.push(`[SYSTEM] Tiêu đề: ${job.title || 'N/A'}`)
  
  if (job.params && Object.keys(job.params).length > 0) {
    lines.push(`\n[PARAMS] Cấu hình tham số đầu vào:`)
    lines.push(JSON.stringify(job.params, null, 2))
  }
  
  lines.push(`\n[PROGRESS] Tiến độ hiện tại: ${job.progress || 0}%`)
  lines.push(`[STEP] Bước thực thi: ${job.progress_message || 'Đang chuẩn bị...'}`)
  lines.push(`[STATUS] Trạng thái: ${job.status_display || job.status}`)
  if (job.log) {
    lines.push(`\n[NHẬT KÝ CHI TIẾT TỪNG BƯỚC]`)
    lines.push(String(job.log).trimEnd())
  }
  
  if (job.error_message) {
    lines.push(`\n[ERROR] ⚠️ Ghi nhận lỗi phát sinh:`)
    lines.push(job.error_message)
  }
  
  if (job.result_data && Object.keys(job.result_data).length > 0) {
    lines.push(`\n[RESULT] Dữ liệu thành phẩm hoàn tất:`)
    lines.push(JSON.stringify(job.result_data, null, 2))
  }
  
  return lines.join('\n')
}

const generatePublishLogText = (task: any) => {
  if (!task) return 'Không có dữ liệu xuất bản.'
  const lines: string[] = []
  lines.push(`[${task.created_at || new Date().toISOString()}] [INIT] Nhiệm vụ xuất bản #${task.id}`)
  lines.push(`[SYSTEM] Tiêu đề: ${cleanTitle(task.title || '')}`)
  lines.push(`[SCHEDULE] Thời gian hẹn giờ: ${task.scheduled_at ? formatTime(task.scheduled_at) : 'Đăng ngay lập tức'}`)
  lines.push(`[STATUS] Trạng thái: ${task.status_display || task.status}`)
  
  if (task.published_at) {
    lines.push(`[PUBLISHED] Hoàn tất lúc: ${formatTime(task.published_at)}`)
  }
  
  if (task.error_log) {
    lines.push(`\n[ERROR] ⚠️ Lỗi hệ thống: ${task.error_log}`)
  }
  
  lines.push(`\n[PLATFORMS] Kết quả các nền tảng:`)
  const results = task.platform_results || {}
  if (Object.keys(results).length === 0) {
    lines.push('Chưa có phản hồi từ máy chủ nền tảng (Đang xếp hàng chờ).')
  } else {
    for (const [plat, data] of Object.entries(results)) {
      const d: any = data
      lines.push(`  • [${plat}]: ${d?.post_url ? `Thành công (URL: ${d.post_url})` : d?.error ? `LỖI: ${d.error}` : JSON.stringify(d)}`)
    }
  }
  
  lines.push(`\n[CONTENT] Nội dung xuất bản:`)
  lines.push(`Caption: ${task.caption || '(Không có)'}`)
  lines.push(`Hashtags: ${task.hashtags || '(Không có)'}`)
  
  return lines.join('\n')
}

// Mở modal log cho bất kỳ task nào
const openTaskLog = (taskItem: any) => {
  activeLogTask.value = taskItem
}

// Sao chép toàn bộ log vào clipboard
const copyTaskLog = (taskItem: any) => {
  if (!taskItem) return
  let logContent = `=== NHẬT KÝ TÁC VỤ: ${taskItem.title} ===\n`
  logContent += `Loại: ${taskItem.type}\n`
  logContent += `Trạng thái: ${taskItem.statusText}\n`
  logContent += `Thời gian: ${taskItem.timeDisplay}\n`
  logContent += `Mã ID: ${taskItem.raw?.id}\n\n`

  if (taskItem.type === 'FLOW') {
    logContent += `--- CHI TIẾT FLOW ENGINE ---\n`
    logContent += `Đã tạo: ${taskItem.raw.created_videos_count}/${taskItem.raw.video_count}\n`
    logContent += `Thời lượng: ${taskItem.raw.duration_per_video}s\n`
    logContent += `Số clip trộn: ${taskItem.raw.sources_per_video || 3}\n`
    logContent += `Giọng đọc: ${taskItem.raw.voice || 'Mặc định'}\n\n`
    logContent += `--- CONSOLE LOG ---\n`
    logContent += taskItem.raw.log || 'Không có nhật ký.'
  } else if (taskItem.type === 'JOB') {
    logContent += generateJobLogText(taskItem.raw)
  } else if (taskItem.type === 'PUBLISH') {
    logContent += generatePublishLogText(taskItem.raw)
  }

  if (process.client && navigator.clipboard) {
    navigator.clipboard.writeText(logContent)
    showToast('📋 Đã sao chép toàn bộ nhật ký tác vụ vào bộ nhớ tạm!', 'success')
  }
}

// Tải dữ liệu
const fetchFlows = async () => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/flows/`, { headers: getFetchHeaders() })
    flowList.value = res.results || res || []
  } catch (err) {
    console.error('Lỗi tải danh sách Flows:', err)
  }
}

const fetchJobs = async () => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/jobs/`)
    jobList.value = res.results || res || []
  } catch (err) {
    console.error('Lỗi tải danh sách Jobs:', err)
  }
}

const fetchPublishingTasks = async () => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/tasks/`, { headers: getFetchHeaders() })
    publishingList.value = res.results || res || []
  } catch (err) {
    console.error('Lỗi tải danh sách Publishing Tasks:', err)
  }
}

const refreshAll = async () => {
  isLoading.value = true
  await Promise.all([fetchFlows(), fetchJobs(), fetchPublishingTasks()])
  isLoading.value = false
}

// Xử lý Flow actions
const resumeFlow = async (f: any) => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/flows/${f.id}/resume/`, {
      method: 'POST',
      headers: getFetchHeaders()
    })
    showToast(`🚀 ${res?.message || 'Đã kích hoạt chạy tiếp Flow!'}`, 'success')
    await fetchFlows()
  } catch (err: any) {
    showToast('Lỗi: ' + (err.data?.error || err.message), 'error')
  }
}

const stopFlow = async (f: any) => {
  if (!confirm(`Bạn có chắc muốn dừng và chốt ${f.created_videos_count} video của Flow này không?`)) return
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/flows/${f.id}/stop/`, {
      method: 'POST',
      headers: getFetchHeaders()
    })
    showToast(`✅ ${res?.message || 'Đã dừng Flow!'}`, 'success')
    await fetchFlows()
  } catch (err: any) {
    showToast('Lỗi: ' + (err.data?.error || err.message), 'error')
  }
}

const deleteFlowItem = async (f: any) => {
  if (!confirm(`Bạn có chắc muốn xóa lịch sử Flow "${f.name}" không?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/flows/${f.id}/`, {
      method: 'DELETE',
      headers: getFetchHeaders()
    })
    flowList.value = flowList.value.filter(item => item.id !== f.id)
    showToast('🗑️ Đã xóa Flow thành công!', 'success')
  } catch (err: any) {
    showToast('Lỗi: ' + (err.data?.error || err.message), 'error')
  }
}

// Xử lý Job (Render Đơn) actions
const previewJobVideo = (job: any) => {
  if (job.result_data && (job.result_data.file || job.result_data.file_url)) {
    const rawPath = job.result_data.file_url || job.result_data.file
    const formatted = formatVideoUrl(rawPath)
    const title = job.result_data.title || job.title
    modalVideo.value = {
      title,
      duration: job.result_data.duration || 40,
      file: formatted,
      file_url: formatted,
      caption: job.result_data.caption || getDefaultCaption(title)
    }
  }
}

const clearAllJobs = async () => {
  if (!confirm('Bạn có chắc chắn muốn dọn sạch các tác vụ Render đơn lẻ đã xong hoặc đã hủy không?')) return
  try {
    await $fetch(`${apiBase}/api/v1/jobs/clear-all/`, { method: 'POST' })
    await fetchJobs()
    showToast('✅ Đã dọn sạch các tác vụ Render đơn!', 'success')
  } catch (err: any) {
    showToast('Lỗi khi dọn hàng đợi: ' + (err.data?.error || err.message), 'error')
  }
}

const retryJob = async (job: any) => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/jobs/${job.id}/retry/`, { method: 'POST' })
    showToast(res?.message || 'Đã khởi động lại tác vụ render!', 'success')
    await fetchJobs()
  } catch (err: any) {
    showToast('Lỗi khi thử lại: ' + (err.data?.error || err.message), 'error')
  }
}

const cancelJob = async (job: any) => {
  if (!confirm(`Bạn có chắc muốn hủy tác vụ "${job.title}" không?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/jobs/${job.id}/cancel/`, { method: 'POST' })
    await fetchJobs()
    showToast('Đã gửi yêu cầu hủy tác vụ!', 'info')
  } catch (err: any) {
    showToast('Lỗi khi hủy job: ' + (err.data?.error || err.message), 'error')
  }
}

const deleteJob = async (job: any) => {
  try {
    await $fetch(`${apiBase}/api/v1/jobs/${job.id}/`, { method: 'DELETE' })
    jobList.value = jobList.value.filter(j => j.id !== job.id)
    showToast('🗑️ Đã xóa tác vụ thành công!', 'success')
  } catch (err: any) {
    showToast('Lỗi khi xóa job: ' + (err.data?.error || err.message), 'error')
  }
}

// Xử lý Publishing Task actions
const triggerPublishNow = async (task: any) => {
  if (!confirm(`Bạn có chắc muốn đăng bài "${cleanTitle(task.title)}" ngay lập tức lên các kênh không?`)) return
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/tasks/${task.id}/publish-now/`, {
      method: 'POST',
      headers: getFetchHeaders()
    })
    showToast(`🚀 ${res?.message || 'Đã bắt đầu đăng bài ngay!'}`, 'success')
    await fetchPublishingTasks()
  } catch (err: any) {
    showToast('Lỗi: ' + (err.data?.error || err.message), 'error')
  }
}

const cancelPublishSchedule = async (task: any) => {
  if (!confirm(`Bạn có chắc muốn hủy lịch hẹn giờ của bài "${cleanTitle(task.title)}" không?`)) return
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/tasks/${task.id}/cancel-schedule/`, {
      method: 'POST',
      headers: getFetchHeaders()
    })
    showToast(`✅ ${res?.message || 'Đã hủy lịch thành công!'}`, 'success')
    await fetchPublishingTasks()
  } catch (err: any) {
    showToast('Lỗi: ' + (err.data?.error || err.message), 'error')
  }
}

const deletePublishTask = async (task: any) => {
  if (!confirm(`Bạn có chắc muốn xóa nhiệm vụ "${cleanTitle(task.title)}" khỏi danh sách không?`)) return
  try {
    await $fetch(`${apiBase}/api/v1/publishing/tasks/${task.id}/`, {
      method: 'DELETE',
      headers: getFetchHeaders()
    })
    publishingList.value = publishingList.value.filter(t => t.id !== task.id)
    showToast('🗑️ Đã xóa nhiệm vụ khỏi danh sách!', 'success')
  } catch (err: any) {
    showToast('Lỗi: ' + (err.data?.error || err.message), 'error')
  }
}

const retryYoutubeTask = async (task: any) => {
  try {
    const res = await $fetch<any>(`${apiBase}/api/v1/publishing/tasks/${task.id}/retry/`, {
      method: 'POST',
      headers: getFetchHeaders(),
      body: { platform: 'YOUTUBE' }
    })
    showToast(`🚀 ${res?.message || 'Đã kích hoạt thử lại trong nền!'}`, 'success')
    await fetchPublishingTasks()
  } catch (err: any) {
    showToast('Lỗi thử lại: ' + (err.data?.error || err.message), 'error')
  }
}

// Dọn dẹp tác vụ kẹt
const cleanStuckTasks = async () => {
  const stuckFlows = flowList.value.filter(f => f.status === 'RENDERING' && f.created_videos_count < f.video_count)
  const stuckJobs = jobList.value.filter(j => j.status === 'PROCESSING')
  const stuckPublishes = publishingList.value.filter(t => t.status === 'PROCESSING')

  if (stuckFlows.length === 0 && stuckJobs.length === 0 && stuckPublishes.length === 0) {
    showToast('🎉 Hệ thống sạch sẽ! Không phát hiện tác vụ nào bị kẹt.', 'info')
    return
  }

  if (!confirm(`Phát hiện ${stuckFlows.length} Flow, ${stuckJobs.length} Job render và ${stuckPublishes.length} bài đăng có dấu hiệu kẹt. Bạn có muốn dọn dẹp không?`)) return

  for (const f of stuckFlows) {
    await $fetch(`${apiBase}/api/v1/flows/${f.id}/stop/`, { method: 'POST', headers: getFetchHeaders() }).catch(() => {})
  }
  for (const j of stuckJobs) {
    await $fetch(`${apiBase}/api/v1/jobs/${j.id}/cancel/`, { method: 'POST' }).catch(() => {})
  }
  for (const p of stuckPublishes) {
    await $fetch(`${apiBase}/api/v1/publishing/tasks/${p.id}/`, { method: 'DELETE', headers: getFetchHeaders() }).catch(() => {})
  }

  await refreshAll()
  showToast('✨ Đã dọn dẹp các tác vụ bị kẹt thành công!', 'success')
}

// Chuẩn hóa dữ liệu hợp nhất
const combinedTasks = computed(() => {
  const items: any[] = []

  // 1. Map Flows (AI Tự Làm Video)
  flowList.value.forEach(f => {
    const isCompleted = f.status === 'COMPLETED'
    const isFailed = f.status === 'FAILED'
    const isRendering = f.status === 'RENDERING' || f.status === 'CRAWLING'
    const isAttention = (isRendering && f.created_videos_count < f.video_count) || isFailed

    let statusType: 'RUNNING' | 'SCHEDULED' | 'COMPLETED' | 'ATTENTION' = 'COMPLETED'
    if (isFailed || (isRendering && f.created_videos_count < f.video_count)) {
      statusType = 'ATTENTION'
    } else if (isRendering) {
      statusType = 'RUNNING'
    }

    let statusText = f.status_display || f.status
    let statusIcon = '✅'
    let badgeClass = 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'

    if (isRendering) {
      statusText = `Đang Cắt Ghép (${f.created_videos_count}/${f.video_count})`
      statusIcon = '⏳'
      badgeClass = 'bg-amber-500/20 text-amber-300 border border-amber-500/30 animate-pulse'
    } else if (isFailed) {
      statusText = 'Lỗi'
      statusIcon = '⚠️'
      badgeClass = 'bg-rose-500/20 text-rose-300 border border-rose-500/30'
    }

    items.push({
      uniqueKey: `flow_${f.id}`,
      type: 'FLOW',
      title: f.name,
      subtitle: `Độ dài: ${f.duration_per_video}s • Trộn ${f.sources_per_video || 3} clip • Giọng: ${f.voice || 'Mặc định'}`,
      statusType,
      statusText,
      statusIcon,
      badgeClass,
      isAttention,
      platforms: ['FACTORY'],
      timeDisplay: formatTime(f.created_at),
      createdTimestamp: new Date(f.created_at).getTime(),
      raw: f
    })
  })

  // 2. Map Jobs (Render Đơn / Remix / Batch TikTok / Crawl)
  jobList.value.forEach(j => {
    const isProcessing = j.status === 'PROCESSING' || j.status === 'PENDING'
    const isFailed = j.status === 'FAILED'
    const isCompleted = j.status === 'COMPLETED'
    const isAttention = isFailed

    let statusType: 'RUNNING' | 'SCHEDULED' | 'COMPLETED' | 'ATTENTION' = 'COMPLETED'
    if (isFailed) {
      statusType = 'ATTENTION'
    } else if (isProcessing) {
      statusType = 'RUNNING'
    }

    let statusText = `${j.status_display || j.status} (${j.progress || 0}%)`
    let statusIcon = '✅'
    let badgeClass = 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'

    if (isProcessing) {
      statusIcon = '⏳'
      badgeClass = 'bg-blue-500/20 text-blue-300 border border-blue-500/30 animate-pulse'
    } else if (isFailed) {
      statusIcon = '⚠️'
      badgeClass = 'bg-rose-500/20 text-rose-300 border border-rose-500/30'
    }

    const typeDesc = j.job_type === 'REMIX' ? 'Cắt ghép Remix' : j.job_type === 'BATCH_TIKTOK' ? 'Tải TikTok & Cắt' : 'Thu thập clip'
    items.push({
      uniqueKey: `job_${j.id}`,
      type: 'JOB',
      title: j.title || 'Render Video',
      subtitle: `${typeDesc} • ${j.progress_message || 'Đang xử lý'}`,
      statusType,
      statusText,
      statusIcon,
      badgeClass,
      isAttention,
      platforms: ['FACTORY'],
      timeDisplay: formatTime(j.created_at),
      createdTimestamp: new Date(j.created_at).getTime(),
      raw: j
    })
  })

  // 3. Map Publishing Tasks
  publishingList.value.forEach(p => {
    const isScheduled = p.status === 'SCHEDULED'
    const isProcessing = p.status === 'PROCESSING'
    const isCompleted = p.status === 'COMPLETED'
    const isFailed = p.status === 'FAILED'

    const results = p.platform_results || {}
    const hasPlatformError = Object.values(results).some((r: any) => r && r.error)
    const isAttention = hasPlatformError || isFailed || isProcessing

    let statusType: 'RUNNING' | 'SCHEDULED' | 'COMPLETED' | 'ATTENTION' = 'COMPLETED'
    if (isScheduled) {
      statusType = 'SCHEDULED'
    } else if (isProcessing) {
      statusType = 'RUNNING'
    } else if (isAttention) {
      statusType = 'ATTENTION'
    }

    let statusText = p.status_display || p.status
    let statusIcon = '✅'
    let badgeClass = 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'

    if (isScheduled) {
      const isCloudScheduled = Boolean(p.platform_results?.TIKTOK?.is_scheduled_on_platform)
      statusText = isCloudScheduled ? `☁️ Lên lịch TikTok: ${formatTime(p.scheduled_at)}` : `Hẹn: ${formatTime(p.scheduled_at)}`
      statusIcon = isCloudScheduled ? '☁️' : '⏰'
      badgeClass = isCloudScheduled ? 'bg-teal-500/20 text-teal-300 border border-teal-500/40 shadow-sm shadow-teal-500/10' : 'bg-purple-500/20 text-purple-300 border border-purple-500/30'
    } else if (isProcessing) {
      statusText = 'Đang Tải Lên...'
      statusIcon = '⏳'
      badgeClass = 'bg-blue-500/20 text-blue-300 border border-blue-500/30 animate-pulse'
    } else if (hasPlatformError) {
      statusText = 'Có Kênh Bị Lỗi'
      statusIcon = '⚠️'
      badgeClass = 'bg-rose-500/20 text-rose-300 border border-rose-500/30'
    }

    const attachedPlats: string[] = []
    if (results.TIKTOK) attachedPlats.push('TIKTOK')
    if (results.SHOPEE) attachedPlats.push('SHOPEE')
    if (results.FACEBOOK) attachedPlats.push('FACEBOOK')
    if (results.YOUTUBE) attachedPlats.push('YOUTUBE')

    items.push({
      uniqueKey: `pub_${p.id}`,
      type: 'PUBLISH',
      title: cleanTitle(p.title),
      subtitle: p.caption ? `Mô tả: ${p.caption}` : 'Không có mô tả phụ',
      statusType,
      statusText,
      statusIcon,
      badgeClass,
      isAttention,
      platforms: attachedPlats,
      timeDisplay: formatTime(p.created_at),
      createdTimestamp: new Date(p.created_at).getTime(),
      raw: p
    })
  })

  // Sắp xếp theo mới nhất trước
  return items.sort((a, b) => b.createdTimestamp - a.createdTimestamp)
})

// Bộ lọc
const filteredCombinedTasks = computed(() => {
  return combinedTasks.value.filter(item => {
    // 1. Filter theo Loại tác vụ
    if (taskTypeFilter.value !== 'ALL' && item.type !== taskTypeFilter.value) {
      return false
    }

    // 2. Filter theo Trạng thái
    if (statusFilter.value !== 'ALL' && item.statusType !== statusFilter.value) {
      return false
    }

    // 3. Filter theo Nền tảng
    if (platformFilter.value !== 'ALL') {
      if (item.type === 'FLOW' || item.type === 'JOB') return false
      if (!item.platforms.includes(platformFilter.value)) return false
    }

    // 4. Tìm kiếm từ khóa
    if (searchQuery.value.trim()) {
      const q = searchQuery.value.toLowerCase().trim()
      const matchTitle = (item.title || '').toLowerCase().includes(q)
      const matchSub = (item.subtitle || '').toLowerCase().includes(q)
      if (!matchTitle && !matchSub) return false
    }

    return true
  })
})

// Metrics
const totalTasksCount = computed(() => flowList.value.length + jobList.value.length + publishingList.value.length)
const runningTasksCount = computed(() => combinedTasks.value.filter(t => t.statusType === 'RUNNING').length)
const scheduledTasksCount = computed(() => combinedTasks.value.filter(t => t.statusType === 'SCHEDULED').length)
const completedTasksCount = computed(() => combinedTasks.value.filter(t => t.statusType === 'COMPLETED').length)
const attentionTasksCount = computed(() => combinedTasks.value.filter(t => t.isAttention).length)


// Modal log luôn bám theo dữ liệu mới nhất của task (3 giây/lần) + tự cuộn xuống dòng mới
watch(() => combinedTasks.value, (list: any[]) => {
  const cur = activeLogTask.value
  if (!cur) return
  const fresh = list.find((t: any) => t.raw?.id === cur.raw?.id && t.type === cur.type)
  if (fresh) activeLogTask.value = fresh
})

watch(() => [activeLogTask.value?.raw?.log, activeLogTask.value?.raw?.progress_message], async () => {
  await nextTick()
  document.querySelectorAll<HTMLElement>('.task-log-scroll').forEach((el) => {
    const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 140
    if (nearBottom || el.dataset.init !== '1') {
      el.scrollTop = el.scrollHeight
      el.dataset.init = '1'
    }
  })
})

watch(activeLogTask, (v) => {
  if (v && !logClock) logClock = setInterval(() => { logNow.value = Date.now() }, 1000)
  if (!v && logClock) { clearInterval(logClock); logClock = null }
  document.querySelectorAll<HTMLElement>('.task-log-scroll').forEach((el) => { el.dataset.init = '' })
})

const startPolling = () => {
  if (pollTimer) return
  pollTimer = setInterval(async () => {
    const hasRunning = runningTasksCount.value > 0
    if (hasRunning) {
      await Promise.all([fetchFlows(), fetchJobs(), fetchPublishingTasks()])
    }
  }, 3000)
}

const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

onMounted(async () => {
  await refreshAll()
  startPolling()
})

onUnmounted(() => {
  stopPolling()
})
</script>

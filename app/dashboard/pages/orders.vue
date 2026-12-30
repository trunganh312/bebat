<template>
  <div class="space-y-6 max-w-7xl mx-auto pb-12">
    <!-- HEADER -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-5">
      <div class="flex items-center space-x-3">
        <span class="p-2.5 bg-gradient-to-tr from-amber-500 to-orange-500 rounded-2xl text-2xl shadow-lg shadow-orange-500/20">🧾</span>
        <div>
          <h2 class="text-xl font-black text-white tracking-tight">Đơn Hàng & Lãi Lỗ — {{ activeProfile?.name || 'Shop' }}</h2>
          <p class="text-xs text-slate-400 mt-0.5">
            Thực thu = người mua trả − phí sàn − phí ship người bán chịu − hoàn tiền. Đơn hủy/trả hàng không tính doanh thu và giá vốn.
          </p>
        </div>
      </div>
      <button type="button" @click="refreshAll" :disabled="isLoading"
        class="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-bold rounded-xl border border-slate-700 cursor-pointer disabled:opacity-50">
        <span :class="{ 'animate-spin inline-block': isLoading }">🔄</span> Làm mới
      </button>
    </div>

    <!-- IMPORT -->
    <div class="bg-slate-950/80 border border-slate-800 p-4 rounded-xl flex flex-col md:flex-row md:items-center gap-3">
      <div class="text-sm font-bold text-slate-200 shrink-0">📥 Nhập báo cáo đơn (.xlsx / .csv)</div>
      <select v-model="importPlatform" class="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2">
        <option value="SHOPEE">Shopee</option>
        <option value="TIKTOK">TikTok Shop</option>
      </select>
      <input ref="fileInput" type="file" accept=".xlsx,.xlsm,.csv" class="text-xs text-slate-300 file:mr-3 file:px-3 file:py-2 file:rounded-lg file:border-0 file:bg-slate-800 file:text-slate-200" />
      <button type="button" @click="importFile" :disabled="importing"
        class="px-4 py-2 bg-orange-500 hover:bg-orange-400 text-white text-xs font-bold rounded-xl cursor-pointer disabled:opacity-50">
        {{ importing ? 'Đang nhập...' : 'Nhập đơn' }}
      </button>
      <span v-if="importMessage" class="text-xs" :class="importError ? 'text-rose-400' : 'text-emerald-400'">{{ importMessage }}</span>
    </div>

    <!-- NHẬP QUYẾT TOÁN -->
    <div class="bg-slate-950/80 border border-slate-800 p-4 rounded-xl flex flex-col md:flex-row md:items-center gap-3">
      <div class="text-sm font-bold text-slate-200 shrink-0">💰 Nhập file quyết toán TikTok (Tài chính &gt; Giao dịch)</div>
      <input ref="settlementInput" type="file" accept=".xlsx,.xlsm" class="text-xs text-slate-300 file:mr-3 file:px-3 file:py-2 file:rounded-lg file:border-0 file:bg-slate-800 file:text-slate-200" />
      <button type="button" @click="importSettlement" :disabled="settling"
        class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl cursor-pointer disabled:opacity-50">
        {{ settling ? 'Đang nhập...' : 'Nhập quyết toán' }}
      </button>
      <span v-if="settlementMessage" class="text-xs" :class="settlementError ? 'text-rose-400' : 'text-emerald-400'">{{ settlementMessage }}</span>
    </div>

    <!-- FILTERS -->
    <div class="flex flex-wrap gap-2.5 items-center bg-slate-950/60 border border-slate-800 rounded-xl p-3">
      <div class="flex bg-slate-900 border border-slate-800 rounded-xl p-1">
        <button v-for="t in platformTabs" :key="t.value" type="button" @click="platform = t.value; loadOrders()"
          class="px-3 py-1.5 text-xs font-bold rounded-lg cursor-pointer whitespace-nowrap"
          :class="platform === t.value ? 'bg-orange-500 text-white' : 'text-slate-400 hover:text-slate-200'">{{ t.label }}</button>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="s in stageTabs" :key="s.value" type="button" @click="stage = s.value; loadOrders()"
          class="px-2.5 py-1.5 text-xs font-bold rounded-lg border cursor-pointer"
          :class="stage === s.value ? 'bg-rose-500/20 text-rose-200 border-rose-500/50' : 'bg-slate-900 text-slate-400 border-slate-700 hover:text-slate-200'">
          {{ s.label }}<span v-if="s.count !== null" class="ml-1 opacity-70">{{ s.count }}</span>
        </button>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="t in statusTabs" :key="t.value" type="button" @click="statusFilter = t.value; loadOrders()"
          class="px-2.5 py-1.5 text-xs font-bold rounded-lg border cursor-pointer whitespace-nowrap"
          :class="statusFilter === t.value ? 'bg-emerald-500/20 text-emerald-200 border-emerald-500/50' : 'bg-slate-900 text-slate-400 border-slate-700 hover:text-slate-200'">
          {{ t.label }}<span v-if="t.count !== null" class="ml-1 opacity-70">{{ t.count }}</span>
        </button>
      </div>
      <input v-model="filters.q" @keyup.enter="loadOrders" placeholder="Tìm mã đơn / sản phẩm / SKU"
        class="flex-1 min-w-[220px] bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2" />
      <div class="flex flex-wrap gap-1.5">
        <button v-for="p in datePresets" :key="p.key" type="button" @click="applyPreset(p.key)"
          class="px-2.5 py-1.5 text-xs font-bold rounded-lg border cursor-pointer"
          :class="activePreset === p.key ? 'bg-sky-500/20 text-sky-300 border-sky-500/40' : 'bg-slate-900 text-slate-400 border-slate-700 hover:text-slate-200'">
          {{ p.label }}
        </button>
      </div>
      <input v-model="filters.from" type="date" @change="activePreset = 'custom'; loadOrders()" class="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2" />
      <input v-model="filters.to" type="date" @change="activePreset = 'custom'; loadOrders()" class="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-3 py-2" />
    </div>

    <!-- KPI TỔNG QUAN (theo sàn đang chọn) -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-2">
      <div v-for="k in kpiTiles" :key="k.label" class="bg-slate-950/80 border border-slate-800 rounded-xl p-3">
        <div class="text-[10px] uppercase tracking-wide text-slate-500">{{ k.label }}</div>
        <div class="text-base font-black mt-1" :class="k.color || 'text-white'">{{ k.value }}</div>
        <div v-if="k.sub" class="text-[10px] text-slate-500 mt-0.5">{{ k.sub }}</div>
      </div>
    </div>

    <!-- SUMMARY -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
      <div v-for="p in summaryCards" :key="p.key" class="bg-slate-950/80 border border-slate-800 p-4 rounded-xl">
        <div class="flex items-center justify-between">
          <span class="text-sm font-bold text-white">{{ p.label }}</span>
          <span class="text-[11px] text-slate-400">{{ p.bucket?.orders || 0 }} đơn · {{ p.bucket?.sold_orders || 0 }} tính doanh thu</span>
        </div>
        <div class="grid grid-cols-2 gap-2 mt-3 text-xs">
          <div class="text-slate-400">Người mua trả</div><div class="text-right text-slate-200">{{ fmt(p.bucket?.buyer_paid) }}</div>
          <div class="text-slate-400">Phí sàn + ship + hoàn</div><div class="text-right text-rose-300">−{{ fmt(sumCosts(p.bucket)) }}</div>
          <div class="text-slate-400" title="Chỉ trừ phí đã có trong dữ liệu. Chưa trừ phí sàn nếu chưa nhập file đối soát.">Thu nhập ước tính</div><div class="text-right text-slate-100 font-semibold">{{ fmt(p.bucket?.net) }}</div>
          <div class="text-slate-400">Giá nhập</div><div class="text-right text-slate-200">−{{ fmt(p.bucket?.cost) }}</div>
          <div class="text-slate-400 font-bold">Lãi / lỗ</div>
          <div class="text-right font-black" :class="(p.bucket?.profit || 0) >= 0 ? 'text-emerald-400' : 'text-rose-400'">{{ fmt(p.bucket?.profit) }}</div>
        </div>
        <div v-if="(p.bucket?.missing_cost_orders || 0) > 0" class="mt-2 text-[11px] text-amber-400">
          ⚠ {{ p.bucket.missing_cost_orders }} đơn thiếu giá nhập — lãi lỗ chưa đủ.
        </div>
      </div>
    </div>

    <!-- MISSING COST -->
    <div v-if="unmapped.length" class="bg-amber-500/5 border border-amber-500/30 p-4 rounded-xl">
      <div class="text-sm font-bold text-amber-300 mb-3">Sản phẩm chưa có giá nhập ({{ unmapped.length }}) — nhập để tính lãi lỗ</div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-2">
        <div v-for="u in unmapped" :key="u.key" class="flex items-center gap-2 bg-slate-950/70 border border-slate-800 rounded-lg p-2">
          <div class="flex-1 min-w-0">
            <div class="text-xs text-slate-200 truncate">{{ u.name || u.sku }}</div>
            <div v-if="u.variation" class="text-[11px] text-amber-300 truncate">Phân loại: {{ u.variation }}</div>
            <div class="text-[10px] text-slate-500">{{ u.sku ? 'SKU ' + u.sku + ' · ' : '' }}{{ u.order_count }} đơn · SL {{ u.quantity }}</div>
          </div>
          <input v-model.number="costDraft[u.key]" type="number" min="0" placeholder="Giá nhập"
            class="w-28 bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-2 py-1.5" />
          <button type="button" @click="saveCost(u)" class="px-2.5 py-1.5 bg-emerald-500/20 text-emerald-300 text-xs font-bold rounded-lg border border-emerald-500/30 cursor-pointer">Lưu</button>
        </div>
      </div>
    </div>

    <!-- TABLE -->
    <div class="bg-slate-950/80 border border-slate-800 rounded-xl overflow-x-auto">
      <table class="min-w-full text-xs">
        <thead class="bg-slate-900 text-slate-400">
          <tr>
            <th class="px-3 py-2 text-left">Mã đơn</th>
            <th class="px-3 py-2 text-left">Trạng thái</th>
            <th class="px-3 py-2 text-right">Người mua trả</th>
            <th class="px-3 py-2 text-right" title="Phí sàn, ship, hoàn và chi phí hoàn/hủy shop chịu">Bị trừ</th>
            <th class="px-3 py-2 text-right" title="Số tiền shop thực nhận sau khi trừ">Về tay</th>
            <th class="px-3 py-2 text-right">Giá nhập</th>
            <th class="px-3 py-2 text-right">Lãi / lỗ</th>
            <th class="px-3 py-2"></th>
          </tr>
        </thead>
        <tbody class="bg-slate-800 text-white font-bold">
          <tr>
            <td class="px-3 py-2 text-xs text-slate-300">Tổng ({{ orders.length }} đơn)</td>
            <td class="px-3 py-2"></td>
            <td class="px-3 py-2 text-right">{{ fmt(totals.buyer_paid) }}</td>
            <td class="px-3 py-2 text-right text-rose-300">−{{ fmt(totals.deducted) }}</td>
            <td class="px-3 py-2 text-right text-sky-300">{{ fmt(totals.received) }}</td>
            <td class="px-3 py-2 text-right">{{ fmt(totals.cost) }}</td>
            <td class="px-3 py-2 text-right" :class="totals.profit >= 0 ? 'text-emerald-400' : 'text-rose-400'">{{ fmt(totals.profit) }}</td>
            <td class="px-3 py-2"></td>
          </tr>
        </tbody>
        <tbody>
          <tr v-for="o in pagedOrders" :key="o.id" class="border-t border-slate-800 hover:bg-slate-900/60">
            <td class="px-3 py-2 font-mono">
              <a v-if="o.platform === 'TIKTOK'" :href="tiktokOrderUrl(o.external_id)" target="_blank" rel="noopener"
                class="text-fuchsia-300 hover:text-fuchsia-200 hover:underline" title="Mở đơn trên TikTok Seller Center">{{ o.external_id }} ↗</a>
              <span v-else class="text-slate-200">{{ o.external_id }}</span>
              <div class="text-[10px] text-slate-500 font-sans">{{ o.platform_label }} · {{ fmtDate(o.ordered_at) }}</div>
            </td>
            <td class="px-3 py-2">
              <span class="inline-block px-2.5 py-1 rounded-md text-[11px] font-bold border whitespace-nowrap" :class="statusClass(o)">
                {{ o.status || '—' }}
              </span>
              <div v-if="o.stage_label" class="mt-1">
                <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-black uppercase tracking-wide border whitespace-nowrap"
                  :class="stageBadgeClass(o.stage)">{{ stageIcon(o.stage) }} {{ o.stage_label }}</span>
              </div>
              <label v-if="o.is_returned || o.stage === 'CANCEL_IN_TRANSIT' || o.stage === 'CANCEL_AFTER_DELIVERY'" class="mt-1.5 inline-flex items-center gap-1.5 text-[11px] font-bold cursor-pointer"
                :class="o.goods_received_back ? 'text-emerald-300' : 'text-orange-300'">
                <input type="checkbox" :checked="o.goods_received_back" @change="toggleReceivedBack(o, $event.target.checked)" class="w-4 h-4 accent-emerald-500 cursor-pointer" />
                {{ o.goods_received_back ? '✔ Đã nhận lại hàng' : 'Chưa nhận lại hàng' }}
              </label>
            </td>
            <td class="px-3 py-2 text-right text-slate-200">{{ fmt(o.buyer_paid) }}</td>
            <td class="px-3 py-2 text-right font-semibold text-rose-300" :title="'Phí sàn ' + fmt(o.platform_fee) + ' · ship ' + fmt(o.shipping_fee) + ' · hoàn ' + fmt(o.refund_amount) + ' · chi phí hoàn/hủy ' + fmt(o.return_cost) + (o.deducted_manual !== null ? ' · lấy từ file quyết toán' : ' · tự tính')">
              {{ o.deducted ? '−' + fmt(o.deducted) : '0' }}
            </td>
            <td class="px-3 py-2 text-right font-black" :class="o.received >= 0 ? 'text-sky-300' : 'text-rose-400'">{{ fmt(o.received) }}</td>
            <td class="px-3 py-2 text-right" :class="o.missing_cost ? 'text-amber-400' : 'text-slate-300'">
              {{ o.counted ? fmt(o.cost_total) + (o.missing_cost ? ' ⚠' : '') : '—' }}
            </td>
            <td class="px-3 py-2 text-right font-black" :class="(o.counted || o.return_cost) ? (o.profit >= 0 ? 'text-emerald-400' : 'text-rose-400') : 'text-slate-500'">
              {{ (o.counted || o.return_cost) ? fmt(o.profit) : '—' }}
            </td>
            <td class="px-3 py-2 text-right">
              <button type="button" @click="openDetail(o)" class="text-[11px] text-sky-300 hover:underline cursor-pointer">Chi tiết</button>
            </td>
          </tr>
          <tr v-if="!orders.length && !isLoading">
            <td colspan="8" class="px-3 py-10 text-center text-slate-500">Chưa có đơn nào. Nhập file báo cáo đơn ở trên để bắt đầu.</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- PHÂN TRANG -->
    <div v-if="orders.length" class="flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-slate-400">
      <div>Hiển thị {{ (page - 1) * pageSize + 1 }}–{{ Math.min(page * pageSize, orders.length) }} / {{ orders.length }} đơn</div>
      <div class="flex items-center gap-1.5">
        <button type="button" @click="page = 1" :disabled="page === 1" class="px-2.5 py-1.5 rounded-lg border border-slate-700 bg-slate-900 disabled:opacity-40 cursor-pointer">«</button>
        <button type="button" @click="page--" :disabled="page === 1" class="px-2.5 py-1.5 rounded-lg border border-slate-700 bg-slate-900 disabled:opacity-40 cursor-pointer">‹ Trước</button>
        <span class="px-3 text-slate-200 font-bold">Trang {{ page }} / {{ totalPages }}</span>
        <button type="button" @click="page++" :disabled="page >= totalPages" class="px-2.5 py-1.5 rounded-lg border border-slate-700 bg-slate-900 disabled:opacity-40 cursor-pointer">Sau ›</button>
        <button type="button" @click="page = totalPages" :disabled="page >= totalPages" class="px-2.5 py-1.5 rounded-lg border border-slate-700 bg-slate-900 disabled:opacity-40 cursor-pointer">»</button>
      </div>
    </div>

    <!-- DETAIL MODAL -->
    <div v-if="detail" class="fixed inset-0 z-50 bg-black/70 flex items-center justify-center p-4" @click.self="detail = null">
      <div class="bg-slate-950 border border-slate-800 rounded-2xl max-w-4xl w-full max-h-[85vh] overflow-auto p-5">
        <div class="flex items-center justify-between mb-3">
          <div class="text-sm font-bold text-white">Đơn {{ detail.external_id }} — {{ detail.platform_label }}</div>
          <button type="button" @click="detail = null" class="text-slate-400 hover:text-white cursor-pointer">✕</button>
        </div>
        <div class="flex flex-wrap items-center gap-3 mb-3">
          <label class="inline-flex items-center gap-2 text-xs text-orange-200">
            Chi phí hoàn/hủy shop chịu (đ):
            <input type="number" min="0" step="1" :value="detail.return_cost || ''" placeholder="0"
              @change="saveReturnCostDetail($event.target.value)"
              class="w-32 text-right bg-slate-900 border border-slate-700 text-orange-200 text-xs rounded-lg px-2 py-1" />
          </label>
          <a v-if="detail.platform === 'TIKTOK'" :href="tiktokOrderUrl(detail.external_id)" target="_blank" rel="noopener"
            class="px-3 py-1.5 bg-fuchsia-600 hover:bg-fuchsia-500 text-white text-xs font-bold rounded-lg">
            🛍️ Mở đơn trên TikTok Seller Center
          </a>
        </div>
        <div class="text-xs text-slate-400 font-bold mb-1">Sản phẩm</div>
        <table class="w-full text-xs mb-4 border border-slate-800 rounded-lg overflow-hidden">
          <thead class="bg-slate-900 text-slate-400">
            <tr>
              <th class="px-3 py-1.5 text-left">Tên</th>
              <th class="px-3 py-1.5 text-left">SKU</th>
              <th class="px-3 py-1.5 text-right">SL</th>
              <th class="px-3 py-1.5 text-right">Thành tiền</th>
              <th class="px-3 py-1.5 text-right">Giá nhập</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(l, i) in detail.lines" :key="i" class="border-t border-slate-800">
              <td class="px-3 py-1.5 text-slate-200">{{ l.name }}<div v-if="l.variation" class="text-[11px] text-amber-300">Phân loại: {{ l.variation }}</div></td>
              <td class="px-3 py-1.5 text-slate-400 font-mono">{{ l.sku || '—' }}</td>
              <td class="px-3 py-1.5 text-right">{{ l.quantity }}</td>
              <td class="px-3 py-1.5 text-right">{{ fmt(l.line_total) }}</td>
              <td class="px-3 py-1.5 text-right" :class="l.cost_unit == null ? 'text-amber-400' : 'text-slate-200'">{{ l.cost_unit == null ? 'Chưa có' : fmt(l.cost_unit) }}</td>
            </tr>
          </tbody>
        </table>
        <div class="text-xs text-slate-400 mb-3">Mọi trường gốc trong file (mỗi dòng sản phẩm là một khối):</div>
        <div v-for="(row, idx) in detail.raw" :key="idx" class="mb-4 border border-slate-800 rounded-lg overflow-hidden">
          <div class="bg-slate-900 px-3 py-1.5 text-[11px] text-slate-400">Dòng {{ idx + 1 }}</div>
          <table class="w-full text-xs">
            <tr v-for="(v, k) in row" :key="k" class="border-t border-slate-800">
              <td class="px-3 py-1.5 text-slate-400 w-1/3">{{ k }}</td>
              <td class="px-3 py-1.5 text-slate-200 break-all">{{ v === null || v === '' ? '—' : v }}</td>
            </tr>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'

const config = useRuntimeConfig()
const apiBase = config.public.apiBase
const { activeProfile, workspaceVersion } = useBrandProfile()

const headers = () => (activeProfile.value?.id ? { 'X-Workspace-Id': activeProfile.value.id } : {})

const platform = ref('ALL')
const platformTabs = [
  { value: 'ALL', label: 'Tất cả' },
  { value: 'SHOPEE', label: 'Shopee' },
  { value: 'TIKTOK', label: 'TikTok Shop' },
]
const filters = ref({ q: '', from: '', to: '' })
const stage = ref('')
const statusFilter = ref('')
const statusTabs = computed(() => {
  const bs = summary.value?.[platform.value]?.by_status || summary.value?.ALL?.by_status || {}
  return [
    { value: '', label: 'Mọi trạng thái', count: null },
    { value: 'Đã hoàn tất', label: 'Đã hoàn tất', count: bs['Đã hoàn tất'] ?? 0 },
    { value: 'Đã vận chuyển', label: 'Đã vận chuyển', count: bs['Đã vận chuyển'] ?? 0 },
    { value: 'Cần vận chuyển', label: 'Cần vận chuyển', count: bs['Cần vận chuyển'] ?? 0 },
  ]
})
const lastQuery = ref(null)
const stageTabs = computed(() => {
  const bs = summary.value?.ALL?.by_stage || {}
  return [
    { value: '', label: 'Mọi giai đoạn', count: null },
    { value: 'CANCEL_BEFORE_SHIP', label: 'Hủy trước khi giao', count: bs.CANCEL_BEFORE_SHIP ?? 0 },
    { value: 'CANCEL_IN_TRANSIT', label: 'Hủy khi đang giao', count: bs.CANCEL_IN_TRANSIT ?? 0 },
    { value: 'CANCEL_AFTER_DELIVERY', label: 'Hủy sau khi giao', count: bs.CANCEL_AFTER_DELIVERY ?? 0 },
    { value: 'RETURN_AFTER_RECEIVE', label: 'Hoàn khi đã nhận', count: bs.RETURN_AFTER_RECEIVE ?? 0 },
  ]
})
const datePresets = [
  { key: 'today', label: 'Hôm nay' },
  { key: '7d', label: '7 ngày' },
  { key: '30d', label: '30 ngày' },
  { key: 'month', label: 'Tháng này' },
  { key: 'all', label: 'Tất cả' },
]
const activePreset = ref('all')
const ymd = (d) => {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}
const applyPreset = (key) => {
  activePreset.value = key
  const today = new Date()
  if (key === 'all') {
    filters.value.from = ''
    filters.value.to = ''
  } else if (key === 'today') {
    filters.value.from = ymd(today)
    filters.value.to = ymd(today)
  } else if (key === '7d' || key === '30d') {
    const start = new Date(today)
    start.setDate(today.getDate() - (key === '7d' ? 6 : 29))
    filters.value.from = ymd(start)
    filters.value.to = ymd(today)
  } else if (key === 'month') {
    filters.value.from = ymd(new Date(today.getFullYear(), today.getMonth(), 1))
    filters.value.to = ymd(today)
  }
  loadOrders()
}
const orders = ref([])
const summary = ref({})
const unmapped = ref([])
const costDraft = ref({})
const isLoading = ref(false)
const importPlatform = ref('SHOPEE')
const importing = ref(false)
const importMessage = ref('')
const importError = ref(false)
const fileInput = ref(null)
const detail = ref(null)

const queryString = (extra = {}, skipStage = false) => {
  const p = new URLSearchParams()
  if (platform.value !== 'ALL') p.set('platform', platform.value)
  if (stage.value && !skipStage) p.set('stage', stage.value)
  if (statusFilter.value) p.set('status', statusFilter.value)
  if (filters.value.q) p.set('q', filters.value.q)
  if (filters.value.from) p.set('from', filters.value.from)
  if (filters.value.to) p.set('to', filters.value.to)
  Object.entries(extra).forEach(([k, v]) => p.set(k, v))
  return p.toString()
}

const fmt = (n) => {
  const v = Number(n || 0)
  return v.toLocaleString('vi-VN', { maximumFractionDigits: 0 })
}
const fmtDate = (iso) => (iso ? new Date(iso).toLocaleString('vi-VN', { dateStyle: 'short', timeStyle: 'short' }) : '—')
const sumCosts = (b) => (b ? (b.fees || 0) + (b.shipping || 0) + (b.refund || 0) : 0)

const summaryCards = computed(() => [
  { key: 'SHOPEE', label: 'Shopee', bucket: summary.value.SHOPEE },
  { key: 'TIKTOK', label: 'TikTok Shop', bucket: summary.value.TIKTOK },
  { key: 'ALL', label: 'Tổng cộng', bucket: summary.value.ALL },
])

const totals = computed(() => {
  const t = { buyer_paid: 0, deducted: 0, received: 0, cost: 0, profit: 0 }
  for (const o of orders.value) {
    t.buyer_paid += o.buyer_paid || 0
    t.deducted += o.deducted || 0
    t.received += o.received || 0
    t.cost += o.counted ? (o.cost_total || 0) : 0
    t.profit += o.profit || 0
  }
  return t
})
const pageSize = 20
const page = ref(1)
const totalPages = computed(() => Math.max(1, Math.ceil(orders.value.length / pageSize)))
const pagedOrders = computed(() => orders.value.slice((page.value - 1) * pageSize, page.value * pageSize))
const kpiTiles = computed(() => {
  // Tính trực tiếp từ đúng danh sách đơn đang hiển thị ở bảng (đã lọc), nên luôn khớp với bảng.
  const list = orders.value
  const money = (n) => fmt(n || 0)
  let sold = 0, cancelled = 0, returned = 0, buyer = 0, net = 0, cost = 0, rc = 0, profit = 0, missing = 0
  for (const o of list) {
    buyer += o.buyer_paid || 0
    rc += o.return_cost || 0
    profit += o.profit || 0
    if (o.is_cancelled) cancelled++
    if (o.is_returned) returned++
    if (o.counted) {
      sold++
      net += o.received || 0
      cost += o.cost_total || 0
      if (o.missing_cost) missing++
    }
  }
  return [
    { label: 'Tổng đơn', value: list.length },
    { label: 'Tính doanh thu', value: sold, color: 'text-emerald-300' },
    { label: 'Đơn hủy', value: cancelled, color: 'text-rose-300' },
    { label: 'Đơn hoàn', value: returned, color: 'text-orange-300' },
    { label: 'Người mua trả', value: money(buyer) },
    { label: 'Thu nhập ước tính', value: money(net), color: 'text-sky-300', sub: 'theo bị trừ đã có' },
    { label: 'Giá nhập', value: money(cost) },
    { label: 'Chi phí hoàn/hủy', value: money(rc), color: 'text-orange-300' },
    { label: 'Lãi / lỗ ước tính', value: money(profit), color: profit >= 0 ? 'text-emerald-400' : 'text-rose-400', sub: missing ? `${missing} đơn thiếu giá nhập` : '' },
    { label: 'Chi phí quảng cáo', value: money(summary.value?.ALL?.ad_cost), color: 'text-fuchsia-300', sub: 'theo khoảng ngày đã chọn' },
    { label: 'Lãi sau quảng cáo', value: money(summary.value?.ALL?.profit_after_ad), color: (summary.value?.ALL?.profit_after_ad || 0) >= 0 ? 'text-emerald-400' : 'text-rose-400' },
  ]
})

const loadOrders = async () => {
  isLoading.value = true
  try {
    const qs = queryString()
    if (qs !== lastQuery.value) {
      page.value = 1
      lastQuery.value = qs
    }
    orders.value = await $fetch(`${apiBase}/api/v1/orders/list/?${qs}`, { headers: headers() })
    summary.value = await $fetch(`${apiBase}/api/v1/orders/summary/?${queryString()}`, { headers: headers() })
  } catch (e) {
    console.error('Tải đơn hàng lỗi', e)
  } finally {
    isLoading.value = false
  }
}

const loadUnmapped = async () => {
  try {
    unmapped.value = await $fetch(`${apiBase}/api/v1/orders/unmapped/`, { headers: headers() })
  } catch (e) {
    console.error('Tải sản phẩm thiếu giá lỗi', e)
  }
}

const refreshAll = async () => {
  await Promise.all([loadOrders(), loadUnmapped()])
}

const importFile = async () => {
  const file = fileInput.value?.files?.[0]
  if (!file) {
    importError.value = true
    importMessage.value = 'Chọn file báo cáo trước.'
    return
  }
  importing.value = true
  importMessage.value = ''
  try {
    const body = new FormData()
    body.append('file', file)
    body.append('platform', importPlatform.value)
    const res = await $fetch(`${apiBase}/api/v1/orders/import/`, { method: 'POST', body, headers: headers() })
    importError.value = false
    importMessage.value = `Đã đọc ${res.rows_read} dòng: thêm ${res.orders_created} đơn, cập nhật ${res.orders_updated} đơn.`
    await refreshAll()
  } catch (e) {
    importError.value = true
    importMessage.value = e?.data?.detail || 'Nhập file thất bại.'
  } finally {
    importing.value = false
  }
}

const settlementInput = ref(null)
const settling = ref(false)
const settlementMessage = ref('')
const settlementError = ref(false)
const importSettlement = async () => {
  const file = settlementInput.value?.files?.[0]
  if (!file) {
    settlementError.value = true
    settlementMessage.value = 'Chọn file quyết toán trước.'
    return
  }
  settling.value = true
  settlementMessage.value = ''
  try {
    const body = new FormData()
    body.append('file', file)
    const res = await $fetch(`${apiBase}/api/v1/orders/import-settlement/`, { method: 'POST', body, headers: headers() })
    settlementError.value = false
    settlementMessage.value = `Đã cập nhật ${res.updated}/${res.orders_in_file} đơn quyết toán${res.not_found ? `, ${res.not_found} đơn không có trong app` : ''}.`
    await refreshAll()
  } catch (e) {
    settlementError.value = true
    settlementMessage.value = e?.data?.detail || 'Nhập quyết toán thất bại.'
  } finally {
    settling.value = false
  }
}

const saveCost = async (u) => {
  const value = Number(costDraft.value[u.key])
  if (!value || value <= 0) return
  try {
    await $fetch(`${apiBase}/api/v1/order-costs/`, {
      method: 'POST',
      body: { key: u.key, display_name: u.name || u.sku, unit_cost: value },
      headers: headers(),
    })
    await refreshAll()
  } catch (e) {
    console.error('Lưu giá nhập lỗi', e)
  }
}

const statusClass = (o) => {
  if (o.is_cancelled) return 'bg-rose-500/20 text-rose-300 border-rose-500/50'
  if (o.is_returned) return 'bg-orange-500/20 text-orange-300 border-orange-500/50'
  const s = (o.status || '').toLowerCase()
  if (s.includes('hoàn tất') || s.includes('completed') || s.includes('hoàn thành') || s.includes('giao thành công')) return 'bg-emerald-500/20 text-emerald-300 border-emerald-500/50'
  if (s.includes('đã vận chuyển') || s.includes('đang giao') || s.includes('shipped')) return 'bg-sky-500/20 text-sky-300 border-sky-500/50'
  if (s.includes('cần vận chuyển') || s.includes('chờ') || s.includes('ready')) return 'bg-amber-500/20 text-amber-300 border-amber-500/50'
  return 'bg-slate-700/40 text-slate-200 border-slate-600'
}

const saveReturnCostDetail = async (raw) => {
  if (!detail.value) return
  const o = detail.value
  await saveReturnCost(o, raw)
  detail.value = await $fetch(`${apiBase}/api/v1/orders/list/${o.id}/`, { headers: headers() })
}

const saveReturnCost = async (o, raw) => {
  const amount = Number(raw || 0)
  if (Number.isNaN(amount) || amount < 0) return
  try {
    await $fetch(`${apiBase}/api/v1/orders/list/${o.id}/return-cost/`, {
      method: 'POST',
      body: { amount: String(amount) },
      headers: headers(),
    })
    await refreshAll()
  } catch (e) {
    console.error('Lưu chi phí hoàn lỗi', e)
    await loadOrders()
  }
}

const toggleReceivedBack = async (o, checked) => {
  try {
    await $fetch(`${apiBase}/api/v1/orders/list/${o.id}/goods-received-back/`, {
      method: 'POST',
      body: { received: checked },
      headers: headers(),
    })
    o.goods_received_back = checked
  } catch (e) {
    console.error('Lưu trạng thái nhận hàng hoàn lỗi', e)
    await loadOrders()
  }
}

const stageBadgeClass = (stage) => ({
  CANCEL_BEFORE_SHIP: 'bg-rose-600 text-white border-rose-400',
  CANCEL_IN_TRANSIT: 'bg-fuchsia-600 text-white border-fuchsia-400',
  CANCEL_AFTER_DELIVERY: 'bg-red-900 text-red-100 border-red-500',
  RETURN_AFTER_RECEIVE: 'bg-orange-500 text-white border-orange-300',
}[stage] || 'bg-slate-700 text-slate-200 border-slate-500')

const stageIcon = (stage) => ({
  CANCEL_BEFORE_SHIP: '⛔',
  CANCEL_IN_TRANSIT: '🚚',
  CANCEL_AFTER_DELIVERY: '📦',
  RETURN_AFTER_RECEIVE: '↩️',
}[stage] || '•')

const tiktokOrderUrl = (orderNo) =>
  `https://seller-vn.tiktok.com/order/detail?order_no=${encodeURIComponent(orderNo)}&shop_region=VN`

const openDetail = async (o) => {
  try {
    detail.value = await $fetch(`${apiBase}/api/v1/orders/list/${o.id}/`, { headers: headers() })
  } catch (e) {
    console.error('Tải chi tiết lỗi', e)
  }
}

onMounted(refreshAll)
watch(workspaceVersion, refreshAll)
</script>

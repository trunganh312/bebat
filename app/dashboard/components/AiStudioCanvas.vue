<template>
  <div class="studio relative h-full w-full bg-[#171717] text-[14px] text-[#ededed]" :style="{ '--zoom': viewport.zoom }">
    <VueFlow
      v-model:nodes="nodes"
      v-model:edges="edges"
      color-mode="dark"
      :min-zoom="0.15"
      :max-zoom="1.6"
      :delete-key-code="isRunning ? null : ['Delete', 'Backspace']"
      :is-valid-connection="canConnect"
      @connect="onConnect"
    >
      <template v-for="t in NODE_TYPES" :key="t" #[`node-${t}`]="p">
        <AiStudioNode :id="p.id" :type="t" :data="p.data" :selected="p.selected" />
      </template>
    </VueFlow>

    <header class="pointer-events-none absolute inset-x-4 top-4 z-10 flex flex-wrap items-center justify-between gap-3 whitespace-nowrap">
      <div class="bar">
        <NuxtLink to="/" class="btn px-2" title="Về Bebat Studio" aria-label="Về Bebat Studio"><ArrowLeft class="h-4 w-4" /></NuxtLink>
        <input v-model="name" maxlength="150" class="w-40 rounded-lg bg-transparent px-2 py-1.5 font-semibold outline-none focus:bg-white/10" aria-label="Tên canvas" @change="save" />
        <div class="relative">
          <button type="button" class="btn px-2" aria-label="Danh sách canvas" :aria-expanded="menu === 'list'" @click="toggle('list')"><ChevronDown class="h-4 w-4" /></button>
          <div v-if="menu === 'list'" class="pop left-0 w-64">
            <div class="max-h-64 overflow-y-auto">
              <button v-for="w in list" :key="w.id" type="button" class="item" :disabled="isRunning" @click="menu = ''; open(w.id)">
                <span class="truncate">{{ w.name }}</span><Check v-if="w.id === currentId" class="h-4 w-4 shrink-0" />
              </button>
            </div>
            <div class="mt-1 border-t border-white/10 pt-1">
              <button type="button" class="item" :disabled="isRunning" @click="menu = ''; create()">Tạo canvas mới<Plus class="h-4 w-4" /></button>
              <button type="button" class="item text-rose-300" :disabled="isRunning" @click="deleting ? remove() : deleting = true">{{ deleting ? 'Bấm lần nữa để xóa hẳn' : 'Xóa canvas này' }}<Trash2 class="h-4 w-4" /></button>
            </div>
          </div>
        </div>
        <span v-if="saveError" class="px-2 text-rose-300">Chưa lưu được</span>
      </div>

      <div class="bar">
        <div class="flex rounded-lg" role="group" aria-label="Chế độ chạy">
          <button type="button" class="btn" :class="mode === 'mock' && 'bg-white/15 !text-white'" :aria-pressed="mode === 'mock'" @click="mode = 'mock'">Giả lập</button>
          <button type="button" class="btn" :class="mode === 'live' && 'bg-white/15 !text-white'" :aria-pressed="mode === 'live'" @click="mode = 'live'">Chạy thật</button>
        </div>
        <div class="relative">
          <button type="button" class="btn tabular-nums" title="Đã chi hôm nay" :aria-expanded="menu === 'limit'" @click="limitInput = String(settings.daily_limit); toggle('limit')">{{ dong(settings.spent_today) }} / {{ dong(settings.daily_limit) }}</button>
          <form v-if="menu === 'limit'" class="pop right-0 w-60 !p-3" @submit.prevent="changeLimit">
            <label for="daily-limit" class="text-[13px] text-[#a3a3a3]">Hạn mức mỗi ngày (đồng)</label>
            <div class="mt-2 flex gap-2">
              <input id="daily-limit" v-model="limitInput" inputmode="numeric" class="w-full min-w-0 rounded-xl bg-[#191919] px-3 py-2 outline-none ring-1 ring-white/15 focus:ring-white/50" />
              <button type="submit" class="rounded-xl bg-[#ededed] px-4 font-semibold text-[#1d1d1d]">Lưu</button>
            </div>
          </form>
        </div>
        <div class="relative">
          <button type="button" class="btn" :class="!settings.key_tail && '!text-[#f0b9c3]'" :aria-expanded="menu === 'key'" @click="keyInput = ''; keyError = ''; toggle('key')">{{ settings.key_tail ? 'Key' : 'Gắn key' }}</button>
          <form v-if="menu === 'key'" class="pop right-0 w-80 whitespace-normal !p-4 max-sm:-right-24" autocomplete="off" @submit.prevent="saveKey">
            <label for="studio-key" class="font-semibold">Key apivn.vn để tạo ảnh và clip</label>
            <p class="mt-1 text-[13px] leading-snug text-[#a3a3a3]">{{ settings.key_tail ? `Đang dùng key có đuôi ${settings.key_tail}. Dán key mới để thay.` : 'Dùng riêng cho trang này, không ảnh hưởng key trộn video.' }}</p>
            <input id="studio-key" v-model="keyInput" type="password" autocomplete="new-password" spellcheck="false" placeholder="Dán key vào đây" class="mt-3 w-full rounded-xl bg-[#191919] px-3 py-2.5 outline-none ring-1 ring-white/15 focus:ring-white/50" />
            <p v-if="keyError" class="mt-2 text-[13px] leading-snug text-[#f0b9c3]" role="alert">{{ keyError }}</p>
            <div class="mt-3 flex items-center justify-between">
              <button v-if="settings.key_tail" type="button" class="btn" :disabled="savingKey" @click="deleting ? removeKey() : deleting = true">{{ deleting ? 'Bấm lần nữa để gỡ' : 'Gỡ key' }}</button><span v-else />
              <button type="submit" class="rounded-full bg-[#ededed] px-5 py-2 font-semibold text-[#1d1d1d] hover:bg-white disabled:opacity-40" :disabled="savingKey || !keyInput.trim()">{{ savingKey ? 'Đang kiểm tra...' : 'Lưu key' }}</button>
            </div>
          </form>
        </div>
        <button v-if="isRunning" type="button" class="flex items-center gap-2 rounded-full bg-[#c9606f] px-5 py-2 font-semibold text-white transition-colors hover:bg-[#d36f7d]" @click="cancel"><Square class="h-3.5 w-3.5 fill-current" />Dừng</button>
        <button v-else type="button" class="flex items-center gap-2 rounded-full bg-[#ededed] px-5 py-2 font-semibold text-[#1d1d1d] transition-colors hover:bg-white disabled:opacity-50" :disabled="!currentId || preparing" @click="next"><Play class="h-3.5 w-3.5 fill-current" />{{ imagesLeft ? 'Tạo ảnh để duyệt' : 'Làm video' }}</button>
      </div>
    </header>

    <AiStudioScript v-if="selected?.type === 'script'" :key="`script-${currentId}`" class="absolute right-4 top-36 z-10 max-h-[calc(100%-232px)] min-[1000px]:top-20 min-[1000px]:max-h-[calc(100%-168px)] w-[400px] max-w-[calc(100%-32px)]" :node="selected" :writing="writing" :locked="isRunning" :has-scenes="nodes.some(n => n.type === 'compose' || n.type === 'video')" @close="select(null)" @write="writeScript" @build="buildScenes" />
    <AiStudioPanel v-else-if="selected" :key="selected.id" class="absolute right-4 top-36 z-10 max-h-[calc(100%-232px)] min-[1000px]:top-20 min-[1000px]:max-h-[calc(100%-168px)] w-[340px]" :node="selected" :models="settings.models" :live="mode === 'live'" @close="select(null)" @remove="removeNode(selected.id)" @library="toLibrary" />

    <div class="bar absolute bottom-20 left-4 z-10 whitespace-nowrap min-[1100px]:bottom-4">
      <button type="button" class="btn px-2" title="Thu nhỏ" aria-label="Thu nhỏ" @click="zoomOut()"><Minus class="h-4 w-4" /></button>
      <span class="w-11 text-center tabular-nums text-[#a3a3a3]">{{ Math.round(viewport.zoom * 100) }}%</span>
      <button type="button" class="btn px-2" title="Phóng to" aria-label="Phóng to" @click="zoomIn()"><Plus class="h-4 w-4" /></button>
      <button type="button" class="btn px-2" title="Vừa màn hình" aria-label="Vừa màn hình" @click="fit"><Maximize class="h-4 w-4" /></button>
      <button type="button" class="btn px-2" title="Tự sắp xếp" aria-label="Tự sắp xếp" @click="tidy"><Network class="h-4 w-4 -rotate-90" /></button>
    </div>

    <div class="absolute bottom-4 left-1/2 z-10 flex -translate-x-1/2 flex-col items-center gap-3 whitespace-nowrap">
      <p v-if="!notice && hint" class="rounded-full bg-[#222] px-4 py-2 text-[#c4c4c4] ring-1 ring-white/[.06] max-sm:max-w-[90vw] max-sm:whitespace-normal max-sm:text-center"><b class="font-semibold text-white">Bước {{ hint.step }}/5</b> {{ hint.text }}</p>
      <p v-if="notice" class="w-max max-w-[min(28rem,90vw)] whitespace-normal rounded-2xl px-4 py-2.5 text-center shadow-xl" :class="notice.error ? 'bg-[#c9606f] text-white' : 'bg-[#ededed] text-[#1d1d1d]'" :role="notice.error ? 'alert' : 'status'">{{ notice.text }}</p>
      <div class="bar">
        <Plus class="ml-3 h-4 w-4 text-[#a3a3a3]" aria-hidden="true" />
        <button v-for="t in NODE_TYPES" :key="t" type="button" class="btn" :title="`Thêm node ${NODE_KINDS[t].name}`" @click="addNode(t)">{{ NODE_KINDS[t].name }}</button>
      </div>
    </div>

    <div v-if="offline" class="absolute inset-0 z-30 flex items-center justify-center bg-[#171717] p-4">
      <div class="w-[420px] max-w-full rounded-[28px] bg-[#242424] p-7 shadow-2xl ring-1 ring-white/[.06]" role="alert">
        <h3 class="text-[20px] font-semibold">Cần khởi động lại app</h3>
        <p class="mt-2 leading-relaxed text-[#b5b5b5]">App đang tắt hoặc đang chạy bản cũ chưa có phần tạo video bằng AI. Tắt hẳn Bebat Studio, mở lại rồi bấm thử lại.</p>
        <div class="mt-6 flex justify-end gap-2">
          <NuxtLink to="/" class="btn">Về trang chính</NuxtLink>
          <button type="button" class="rounded-full bg-[#ededed] px-5 py-2 font-semibold text-[#1d1d1d] hover:bg-white disabled:opacity-50" :disabled="connecting" @click="connect">{{ connecting ? 'Đang thử...' : 'Thử lại' }}</button>
        </div>
      </div>
    </div>

    <div v-if="confirming" class="absolute inset-0 z-20 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm" @click.self="confirming = null" @keydown.esc="confirming = null">
      <div class="w-[420px] rounded-[28px] bg-[#242424] p-7 shadow-2xl ring-1 ring-white/[.06]" role="dialog" aria-modal="true" aria-labelledby="cost-title">
        <h3 id="cost-title" class="text-[20px] font-semibold">Lần chạy này tốn khoảng {{ dong(confirming.cost) }}</h3>
        <p class="mt-2 leading-relaxed text-[#b5b5b5]">{{ confirming.body.images_only ? `Chỉ tạo ${confirming.to_run} ảnh để bạn duyệt, chưa làm clip.` : `Chạy ${confirming.to_run} ô, dùng lại ${confirming.reused} kết quả đã có.` }} Hôm nay còn {{ dong(Math.max(0, confirming.left_today)) }}.</p>
        <p class="mt-3 leading-relaxed text-[#b5b5b5]">Ảnh trên canvas sẽ được gửi tới dịch vụ AI của model đang chọn. Chỉ dùng ảnh người đã đồng ý, và bật nhãn nội dung AI khi đăng.</p>
        <p v-if="!settings.has_key" class="mt-3 leading-relaxed text-rose-300">Chưa có key tạo clip. Đóng bảng này rồi bấm <b>Gắn key</b> ở góc trên.</p>
        <p v-else-if="confirming.cost > confirming.left_today" class="mt-3 text-rose-300">Vượt hạn mức hôm nay.</p>
        <div class="mt-6 flex justify-end gap-2">
          <button type="button" class="btn" @click="confirming = null">Thôi</button>
          <button type="button" class="rounded-full bg-[#ededed] px-5 py-2 font-semibold text-[#1d1d1d] hover:bg-white disabled:opacity-30" :disabled="!settings.has_key || confirming.cost > confirming.left_today" @click="start(confirming)">Đồng ý, chạy</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, provide, ref, shallowRef, watch } from 'vue'
import { addEdge, useVueFlow, VueFlow } from '@xyflow/vue'
import { ArrowLeft, Check, ChevronDown, Maximize, Minus, Network, Play, Plus, Square, Trash2 } from 'lucide-vue-next'
import '@xyflow/vue/style.css'
import '@fontsource/be-vietnam-pro/400.css'
import '@fontsource/be-vietnam-pro/500.css'
import '@fontsource/be-vietnam-pro/600.css'
import { arrange, dong, NODE_KINDS, NODE_TYPES, scriptGraph, STUDIO_KEY, starterGraph, WIRE_COLORS, type NodeState, type StudioAsset } from '~/composables/useAiStudio'

// đầu vào hợp lệ của từng loại node
const ACCEPTS: Record<string, string[]> = { script: [], image: [], compose: ['image', 'compose'], video: ['image', 'compose'], merge: ['video'] }

const api = `${useRuntimeConfig().public.apiBase || 'http://localhost:8008'}`
const base = `${api}/api/v1/ai-studio`
const { fetchVoices } = useVoices()
const { fitView, screenToFlowPosition, updateNodeData, viewport, zoomIn, zoomOut } = useVueFlow()

const nodes = shallowRef<any[]>([])
const edges = shallowRef<any[]>([])
const list = ref<{ id: string; name: string }[]>([])
const currentId = ref('')
const name = ref('')
const states = ref<Record<string, NodeState>>({})
const assets = ref<Record<string, StudioAsset>>({})
const run = ref<any>(null)
const settings = ref({ models: { image: [], video: [] } as any, has_key: false, key_tail: '', daily_limit: 0, spent_today: 0 })
const mode = ref<'mock' | 'live'>('mock')
const confirming = ref<any>(null)
const preparing = ref(false)
const errorNode = ref<string | null>(null)
const writing = ref(false)
const saving = ref(false)
const saveError = ref(false)
const uploading = ref<string | null>(null)
const menu = ref('')
const deleting = ref(false)
const limitInput = ref('')
const keyInput = ref('')
const keyError = ref('')
const savingKey = ref(false)
const notice = ref<{ text: string; error: boolean } | null>(null)
const offline = ref(false)
const connecting = ref(false)
const isRunning = computed(() => !!run.value?.active)

let noticeTimer: any
const say = (text: string, error = false) => {
  notice.value = { text, error }
  clearTimeout(noticeTimer)
  noticeTimer = setTimeout(() => { notice.value = null }, error ? 7000 : 3500)
}
const fail = (e: any, fallback: string) => {
  errorNode.value = e?.data?.node_id || null
  say(e?.data?.error || fallback, true)
}
const toggle = (name: string) => {
  menu.value = menu.value === name ? '' : name
  deleting.value = false
}

// ---------- lưu canvas
let savedJson = ''
let saveTimer: any
let pollTimer: any
let saveChain: Promise<any> = Promise.resolve()

const snapshot = () => ({
  nodes: nodes.value.map(n => ({ id: n.id, type: n.type, position: n.position, data: n.data })),
  edges: edges.value.map(e => ({ id: e.id, source: e.source, target: e.target }))
})

const save = () => {
  clearTimeout(saveTimer)
  saveChain = saveChain.then(async () => {
    const id = currentId.value
    if (!id) return true
    const body = { name: name.value, graph: snapshot() }
    const json = JSON.stringify(body)
    if (json === savedJson) return true
    saving.value = true
    try {
      await $fetch(`${base}/workflows/${id}/`, { method: 'PATCH', body })
      savedJson = json
      saveError.value = false
      const item = list.value.find(w => w.id === id)
      if (item) item.name = name.value
      return true
    } catch {
      saveError.value = true
      return false
    } finally {
      saving.value = false
    }
  })
  return saveChain as Promise<boolean>
}

watch([nodes, edges], () => {
  errorNode.value = null
  clearTimeout(saveTimer)
  saveTimer = setTimeout(save, 800)
})

// ---------- mở / tạo / xóa
const applyState = (s: any) => {
  const wasRunning = isRunning.value
  const before = states.value
  states.value = s.nodes
  run.value = s.run
  dressWires()
  clearTimeout(pollTimer)
  if (isRunning.value) {
    pollTimer = setTimeout(poll, 2000)
  } else if (wasRunning) {
    loadSettings().catch(() => {})
    if (s.run?.status === 'COMPLETED') {
      const merge = nodes.value.find(n => n.type === 'merge' && s.nodes[n.id]?.output)
      const fresh = merge && s.nodes[merge.id].output.id !== before[merge.id]?.output?.id
      say(fresh ? 'Video đã xong.' : 'Đã chạy xong.')
      if (fresh) select(merge.id)
    }
    else if (s.run?.status === 'FAILED') say('Có node bị lỗi, xem dòng chữ đỏ trên node.', true)
    else say('Canvas đã dừng.')
  }
}

const poll = async () => {
  const id = currentId.value
  try {
    const s = await $fetch<any>(`${base}/workflows/${id}/state/`)
    if (id === currentId.value) applyState(s)
  } catch {
    if (id === currentId.value) pollTimer = setTimeout(poll, 5000)
  }
}

const show = async (wf: any) => {
  clearTimeout(pollTimer)
  run.value = null
  currentId.value = wf.id
  name.value = wf.name
  assets.value = wf.assets
  menu.value = ''
  nodes.value = wf.graph.nodes || []
  edges.value = wf.graph.edges || []
  savedJson = JSON.stringify({ name: name.value, graph: snapshot() })
  applyState(wf.state)
  await nextTick()
  setTimeout(fit, 80)
}

// app bản cũ trả về trang HTML cho API chưa có, nên phải kiểm tra trước khi dùng
const loadList = async () => {
  const data = await $fetch<any>(`${base}/workflows/`)
  if (!Array.isArray(data)) throw new Error('Backend chưa có AI Studio')
  list.value = data
}
const loadSettings = async () => {
  const data = await $fetch<any>(`${base}/settings/`)
  if (typeof data?.spent_today !== 'number') throw new Error('Backend chưa có AI Studio')
  settings.value = data
}

const open = async (id: string) => {
  if (!(await save())) return say('Chưa lưu được canvas hiện tại nên chưa chuyển.', true)
  try {
    await show(await $fetch(`${base}/workflows/${id}/`))
  } catch (e) { fail(e, 'Không mở được canvas.') }
}

const create = async () => {
  if (!(await save())) return say('Chưa lưu được canvas hiện tại nên chưa tạo mới.', true)
  try {
    const wf = await $fetch<any>(`${base}/workflows/`, { method: 'POST', body: { name: `Video AI ${list.value.length + 1}`, graph: starterGraph() } })
    await loadList()
    await show(wf)
  } catch (e) { fail(e, 'Không tạo được canvas.') }
}

const remove = async () => {
  if (!currentId.value) return
  menu.value = ''
  try {
    await $fetch(`${base}/workflows/${currentId.value}/`, { method: 'DELETE' })
    clearTimeout(saveTimer)
    currentId.value = ''
    await loadList()
    if (list.value.length) await open(list.value[0].id)
    else await create()
  } catch (e) { fail(e, 'Không xóa được canvas.') }
}

// ---------- node và dây
const typeOf = (id: string) => nodes.value.find(n => n.id === id)?.type || ''
// Vue Flow gọi hàm này cho cả dây có sẵn, nên không được từ chối dây trùng ở đây (addEdge đã tự bỏ qua)
const canConnect = (c: any) => c.source !== c.target && (ACCEPTS[typeOf(c.target)] || []).includes(typeOf(c.source))

const onConnect = (c: any) => {
  // node clip chỉ nhận một ảnh: nối dây mới thì thay dây cũ
  const kept = typeOf(c.target) === 'video' ? edges.value.filter(e => e.target !== c.target) : edges.value
  edges.value = addEdge(c, kept)
  dressWires()
}

// màu dây theo loại dữ liệu, và chạy hoạt ảnh khi node đích đang làm việc
const dressWires = () => {
  edges.value = edges.value.map(e => ({
    ...e,
    style: { stroke: WIRE_COLORS[typeOf(e.source)] },
    animated: isRunning.value && states.value[e.target]?.status === 'RUNNING'
  }))
}

const selected = computed(() => {
  const picked = nodes.value.filter(n => n.selected)
  return picked.length === 1 ? picked[0] : null
})
const select = (id: string | null) => { nodes.value = nodes.value.map(n => ({ ...n, selected: n.id === id })) }

const fit = () => fitView({ padding: { top: '110px', bottom: '135px', left: '40px', right: selected.value ? (selected.value.type === 'script' ? '450px' : '390px') : '40px' }, duration: 250 })
const tidy = async () => {
  nodes.value = arrange(nodes.value, edges.value)
  await nextTick()
  fit()
}

/** Thêm node; nếu đang chọn một node nối được thì đặt bên phải và nối luôn. */
const addNode = (type: string) => {
  // mỗi canvas chỉ có một kịch bản
  const script = type === 'script' && nodes.value.find(n => n.type === 'script')
  if (script) return select(script.id)
  const from = selected.value
  const linked = !!from && ACCEPTS[type].includes(from.type)
  const spot = linked
    ? { x: from.position.x + 350, y: from.position.y + 60 }
    : screenToFlowPosition({ x: window.innerWidth / 2 - 100, y: window.innerHeight / 2 - 150 })
  const position = { ...spot }
  // dời xuống tới khi không đè lên node nào
  while (nodes.value.some(n => Math.abs(n.position.x - position.x) < 280 && Math.abs(n.position.y - position.y) < 480)) position.y += 60
  const id = `${type}-${Date.now().toString(36)}`
  const data = type === 'merge' ? { enable_sub: true } : type === 'image' || type === 'script' ? {} : { prompt: '' }
  nodes.value = [...nodes.value.map(n => ({ ...n, selected: false })), { id, type, position, selected: true, data: { label: '', ...data } }]
  if (linked) {
    edges.value = [...edges.value, { id: `${from.id}-${id}`, source: from.id, target: id }]
    dressWires()
  }
}
// node vừa chọn mà nằm khuất dưới bảng chỉnh hoặc ngoài màn hình thì đưa về chỗ thấy được
watch(() => selected.value?.id, async (id) => {
  if (!id) return
  await nextTick()
  const box = document.querySelector(`.vue-flow__node[data-id="${id}"]`)?.getBoundingClientRect()
  if (!box || box.right > window.innerWidth - (selected.value?.type === 'script' ? 430 : 370) || box.left < 0 || box.top < 70 || box.bottom > window.innerHeight - 70) setTimeout(fit, 60)
})
const removeNode = (id: string) => {
  edges.value = edges.value.filter(e => e.source !== id && e.target !== id)
  nodes.value = nodes.value.filter(n => n.id !== id)
}

const outputOf = (node: any) => (node.type === 'image' ? assets.value[node.data.asset_id] : states.value[node.id]?.output) || null

const inputsOf = (id: string) => {
  const order: string[] = nodes.value.find(n => n.id === id)?.data.order || []
  const rank = (i: string) => order.includes(i) ? order.indexOf(i) : order.length
  return edges.value.filter(e => e.target === id).flatMap(e => {
    const node = nodes.value.find(n => n.id === e.source)
    return node ? [{ id: node.id, label: node.data.label || NODE_KINDS[node.type].name, asset: outputOf(node), speech: node.data.speech }] : []
  }).sort((a, b) => rank(a.id) - rank(b.id))
}

// ---------- kịch bản
const writeScript = async (scenes: number, talk: boolean) => {
  const node = selected.value
  const id = currentId.value
  if (writing.value || node?.type !== 'script') return
  writing.value = true
  try {
    const script = await $fetch<any>(`${base}/script/`, { method: 'POST', body: { idea: node.data.idea, scenes, talk } })
    if (id !== currentId.value) return say('Đã đổi canvas nên bỏ kịch bản vừa viết. Bấm viết lại nếu cần.', true)
    updateNodeData(node.id, script)
    if (/^Video AI( \d+)?$/.test(name.value)) name.value = script.title
    say('Đã viết xong. Đọc lại rồi dựng các cảnh.')
  } catch (e) { fail(e, 'Không viết được kịch bản.') } finally { writing.value = false }
}

const buildScenes = async () => {
  const script = nodes.value.find(n => n.type === 'script')
  if (!script?.data.scenes?.length) return
  const photos = nodes.value.filter(n => n.type === 'image' && n.data.asset_id)
  const graph = scriptGraph(script, photos, script.data.talk === false ? undefined : settings.value.models.video.find((m: any) => m.talks))
  nodes.value = graph.nodes.map(n => ({ ...n, selected: false }))
  edges.value = graph.edges
  dressWires()
  await nextTick()
  setTimeout(fit, 80)
  say(photos.length ? 'Đã dựng xong các cảnh.' : 'Đã dựng xong. Thả ảnh sản phẩm vào ô bên trái rồi chạy.')
}

// ---------- chạy
const prepare = async (extra: { target?: string; force?: string[]; images_only?: boolean } = {}) => {
  if (preparing.value) return
  preparing.value = true
  errorNode.value = null
  try {
    if (!(await save())) return say('Chưa lưu được canvas nên chưa chạy.', true)
    const body = { mode: mode.value, ...extra }
    if (mode.value === 'mock') return await start(body)
    const quote = await $fetch<any>(`${base}/workflows/${currentId.value}/run/`, { method: 'POST', body: { ...body, dry_run: true } })
    if (quote.cost > 0) confirming.value = { ...quote, body }
    else await start({ ...body, approved_cost: 0 })
  } catch (e) { fail(e, 'Không chạy được canvas.') } finally { preparing.value = false }
}

// ảnh chưa có, hoặc mới chỉ là ảnh giả lập trong khi sắp chạy thật
const imagesLeft = computed(() => nodes.value.filter(n => n.type === 'compose' && (!states.value[n.id]?.output || (mode.value === 'live' && states.value[n.id].output?.is_mock))).length)

/** Nút chính: ảnh trước, clip sau. Hỏi máy chủ vì sửa mô tả làm ảnh cũ hết đúng dù vẫn đang hiện. */
const next = async () => {
  if (preparing.value) return
  if (hint.value && hint.value.step < 4) {
    const waiting = nodes.value.find(n => hint.value!.step < 3 ? n.type === 'script' : n.type === 'image' && !n.data.asset_id)
    select(waiting.id)
    return say(hint.value.text)
  }
  if (!nodes.value.some(n => n.type === 'compose')) return prepare()
  preparing.value = true
  let left = 0
  try {
    if (!(await save())) return say('Chưa lưu được canvas nên chưa chạy.', true)
    left = (await $fetch<any>(`${base}/workflows/${currentId.value}/run/`, { method: 'POST', body: { mode: mode.value, images_only: true, dry_run: true } })).to_run
  } catch (e) { return fail(e, 'Không chạy được canvas.') } finally { preparing.value = false }
  await prepare(left ? { images_only: true } : {})
}

/** Việc cần làm tiếp theo, chỉ hiện với canvas dựng từ kịch bản. */
const hint = computed(() => {
  const script = nodes.value.find(n => n.type === 'script')
  if (!script || isRunning.value || writing.value) return null
  if (!script.data.scenes?.length) return { step: 1, text: 'Bấm ô Kịch bản, gõ ý tưởng rồi cho AI viết.' }
  if (!nodes.value.some(n => n.type === 'video')) return { step: 2, text: 'Đọc lại lời nói, rồi dựng các cảnh.' }
  if (nodes.value.some(n => n.type === 'image' && !n.data.asset_id)) return { step: 3, text: 'Thả ảnh sản phẩm thật vào ô bên trái.' }
  if (imagesLeft.value) return { step: 4, text: 'Tạo ảnh để duyệt trước khi trả tiền làm clip.' }
  const merge = nodes.value.find(n => n.type === 'merge')
  const done = merge && states.value[merge.id]?.output
  if (done && !(mode.value === 'live' && done.is_mock)) return null
  return { step: 5, text: 'Ảnh sai thì bấm vào để sửa, đúng thì Làm video.' }
})

const start = async (req: any) => {
  const body = req.body ? { ...req.body, approved_cost: req.cost } : req
  confirming.value = null
  try {
    const res = await $fetch<any>(`${base}/workflows/${currentId.value}/run/`, { method: 'POST', body })
    applyState(res.state)
    if (!res.started) say('Không có gì thay đổi, dùng lại kết quả cũ.')
    loadSettings().catch(() => {})
  } catch (e) { fail(e, 'Không chạy được canvas.') }
}

const cancel = async () => {
  try {
    applyState(await $fetch(`${base}/workflows/${currentId.value}/cancel/`, { method: 'POST' }))
  } catch (e) { fail(e, 'Không dừng được.') }
}

const changeLimit = async () => {
  try {
    settings.value = await $fetch<any>(`${base}/settings/`, { method: 'POST', body: { daily_limit: limitInput.value.replace(/\D/g, '') } })
    menu.value = ''
  } catch (e) { fail(e, 'Không đổi được hạn mức.') }
}

const saveKey = async () => {
  savingKey.value = true
  keyError.value = ''
  try {
    settings.value = await $fetch<any>(`${base}/key/`, { method: 'POST', body: { key: keyInput.value.trim() } })
    keyInput.value = ''
    menu.value = ''
    say('Đã lưu key. Giờ có thể chạy thật.')
  } catch (e: any) { keyError.value = e?.data?.error || 'Chưa lưu được key.' } finally { savingKey.value = false }
}

const removeKey = async () => {
  try {
    settings.value = await $fetch<any>(`${base}/key/`, { method: 'DELETE' })
    menu.value = ''
    say('Đã gỡ key.')
  } catch (e) { fail(e, 'Không gỡ được key.') }
}

const toLibrary = async (asset: StudioAsset, title: string, basket?: string) => {
  try {
    await $fetch(`${base}/assets/${asset.id}/to-library/`, { method: 'POST', body: { title: title || name.value, basket } })
    say(basket ? 'Đã đưa clip vào kho footage.' : 'Đã đưa video vào kho thành phẩm.')
  } catch (e) { fail(e, 'Không đưa vào kho được.') }
}

provide(STUDIO_KEY, {
  isRunning,
  errorNode,
  uploading,
  outputOf,
  inputsOf,
  stateOf: id => states.value[id],
  isBusy: id => isRunning.value && ['PENDING', 'RUNNING'].includes(states.value[id]?.status || ''),
  problemOf: id => !isRunning.value && ['FAILED', 'INTERRUPTED', 'SKIPPED'].includes(states.value[id]?.status || '') ? states.value[id].message : '',
  mediaUrl: asset => asset ? `${api}${asset.url}` : '',
  uploadImage: async (id, file) => {
    if (!file) return
    uploading.value = id
    const body = new FormData()
    body.append('file', file)
    try {
      const asset = await $fetch<StudioAsset>(`${base}/assets/`, { method: 'POST', body })
      assets.value = { ...assets.value, [asset.id]: asset }
      updateNodeData(id, { asset_id: asset.id })
    } catch (e) { fail(e, 'Không tải được ảnh lên.') } finally { uploading.value = null }
  },
  runNode: (id, force) => prepare({ target: id, force: force ? [id] : [] })
})

const connect = async () => {
  if (connecting.value) return
  connecting.value = true
  try {
    await Promise.all([loadSettings(), loadList()])
    offline.value = false
  } catch {
    offline.value = true
  } finally { connecting.value = false }
  if (offline.value) return
  if (list.value.length) await open(list.value[0].id)
  else await create()
}

onMounted(() => {
  fetchVoices()
  connect()
})

onBeforeUnmount(() => {
  clearTimeout(pollTimer)
  clearTimeout(noticeTimer)
  save()
})
</script>

<style>
.studio { color-scheme: dark; font-family: 'Be Vietnam Pro', system-ui, sans-serif; }
.studio * { scrollbar-width: thin; scrollbar-color: rgb(255 255 255 / .18) transparent; }
.studio .bar { @apply pointer-events-auto flex items-center gap-1 rounded-full bg-[#222] p-1.5 shadow-[0_12px_32px_-14px_rgba(0,0,0,.8)] ring-1 ring-white/[.06]; }
.studio .btn { @apply rounded-full px-3.5 py-2 text-[#b5b5b5] max-sm:px-2.5 transition-colors hover:bg-white/10 hover:text-white; }
.studio .pop { @apply absolute top-full z-10 mt-3 rounded-2xl bg-[#262626] p-1.5 shadow-2xl ring-1 ring-white/[.08]; }
.studio .item { @apply flex w-full items-center justify-between gap-2 rounded-xl px-3 py-2 text-left hover:bg-white/10 disabled:opacity-40; }
.studio :is(a, button):focus-visible { outline: 2px solid #fff; outline-offset: 2px; }
/* chia cho mức zoom để tên node luôn đọc được khi thu nhỏ */
.studio-title { font-size: min(calc(13px / var(--zoom)), 30px); line-height: 1.3; }
.studio-note { font-size: min(calc(11px / var(--zoom)), 19px); line-height: 1.55; }
.studio .vue-flow { --xy-background-color: #171717; --xy-edge-stroke-width: 2; --xy-edge-stroke-selected: #fff; }
.studio .vue-flow__edge.selected .vue-flow__edge-path { stroke: #fff !important; }
.studio .vue-flow__handle { width: 14px; height: 14px; border: 3px solid #171717; }
</style>

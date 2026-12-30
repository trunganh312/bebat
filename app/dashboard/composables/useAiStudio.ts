import type { InjectionKey, Ref } from 'vue'

export interface StudioAsset { id: string; kind: 'image' | 'video'; url: string; is_mock: boolean; duration: number }
export interface NodeState { status: string; message: string; is_mock: boolean; output: StudioAsset | null }
export interface StudioModel { id: string; name: string; price: number; durations?: number[]; talks?: boolean }
export interface StudioScene { voice: string; image: string; motion: string }
export interface StudioInput { id: string; label: string; asset: StudioAsset | null; speech?: string }

export interface StudioContext {
  isRunning: Ref<boolean>
  errorNode: Ref<string | null>
  mediaUrl: (asset?: StudioAsset | null) => string
  outputOf: (node: { id: string; type?: string; data: any }) => StudioAsset | null
  stateOf: (id: string) => NodeState | undefined
  inputsOf: (id: string) => StudioInput[]
  isBusy: (id: string) => boolean
  problemOf: (id: string) => string
  uploadImage: (id: string, file?: File) => Promise<void>
  uploading: Ref<string | null>
  runNode: (id: string, force: boolean) => void
}

export const STUDIO_KEY: InjectionKey<StudioContext> = Symbol('ai-studio')

export const NODE_TYPES = ['script', 'image', 'compose', 'video', 'merge'] as const

export const dong = (amount: number) => `${Math.round(amount).toLocaleString('vi-VN')}đ`

export const NODE_KINDS: Record<string, { name: string; empty: string }> = {
  script: { name: 'Kịch bản', empty: 'Bấm vào đây, gõ ý tưởng để AI viết kịch bản' },
  image: { name: 'Ảnh gốc', empty: 'Thả ảnh vào đây' },
  compose: { name: 'Ghép ảnh', empty: 'Chưa có mô tả' },
  video: { name: 'Tạo clip', empty: 'Chưa có mô tả' },
  merge: { name: 'Ghép video', empty: 'Nối các clip vào đây' }
}

// màu dây theo thứ chạy trong dây: ảnh màu xanh bạt, clip màu hồng
export const WIRE_COLORS: Record<string, string> = { image: '#6fb3a8', compose: '#6fb3a8', video: '#d08aa3' }

const COLUMN = 350
const ROW = 520

/** Xếp node theo cột từ trái qua phải, mỗi cột căn giữa theo chiều dọc. */
export const arrange = (nodes: any[], edges: { source: string; target: string }[]) => {
  const depth: Record<string, number> = {}
  const find = (id: string, seen: string[] = []): number => {
    if (depth[id] !== undefined || seen.includes(id)) return depth[id] || 0
    const parents = edges.filter(e => e.target === id).map(e => find(e.source, [...seen, id]) + 1)
    return (depth[id] = Math.max(0, ...parents))
  }
  const columns: any[][] = []
  nodes.forEach(n => (columns[find(n.id)] ||= []).push(n))
  const place: Record<string, { x: number; y: number }> = {}
  columns.forEach((column, x) => {
    // giữ thứ tự trên dưới người dùng đang xếp
    [...column].sort((a, b) => a.position.y - b.position.y)
      .forEach((n, i) => { place[n.id] = { x: x * COLUMN, y: (i - (column.length - 1) / 2) * ROW } })
  })
  return nodes.map(n => ({ ...n, position: place[n.id] }))
}

const newNode = (id: string, type: string, y: number, data: any = {}) => ({ id, type, position: { x: 0, y }, data })

/** Canvas mới: ô kịch bản và một ô ảnh sản phẩm; các cảnh được dựng sau khi có kịch bản. */
export const starterGraph = () => ({
  nodes: arrange([newNode('script', 'script', 0), newNode('img-product', 'image', 1, { label: 'Ảnh sản phẩm' })], []),
  edges: []
})

/**
 * Kịch bản -> canvas: ảnh gốc -> bối cảnh chung -> từng cảnh -> từng clip -> video hoàn chỉnh.
 * Có talkModel thì người trong clip tự nói lời của cảnh; không có thì giọng đọc được lồng ở bước ghép.
 */
export const scriptGraph = (script: any, images: any[], talkModel?: StudioModel) => {
  const line = (scene: StudioScene) => scene.voice.replace(/\s+/g, ' ').trim()
  const photos = images.length ? images : [newNode('img-product', 'image', 1, { label: 'Ảnh sản phẩm' })]
  const nodes = [
    { ...script, position: { x: 0, y: -1 } },
    ...photos.map((n, i) => ({ ...n, selected: false, position: { x: 0, y: i } })),
    newNode('compose-main', 'compose', 0, {
      label: 'Bối cảnh chung',
      prompt: `${script.data.setting}\nSản phẩm trong ảnh gốc đặt ở giữa, thấy trọn vẹn, đúng tỉ lệ thật.`
    })
  ]
  const edges = photos.map(n => [n.id, 'compose-main'])
  script.data.scenes.forEach((scene: StudioScene, i: number) => {
    const n = i + 1
    nodes.push(newNode(`scene-${n}`, 'compose', i, { label: `Cảnh ${n}`, prompt: `${scene.image}\nCùng nhân vật, cùng nơi và cùng sản phẩm như ảnh tham chiếu.` }))
    nodes.push(newNode(`clip-${n}`, 'video', i, { label: `Clip ${n}`, prompt: scene.motion, ...(talkModel ? { model: talkModel.id, duration: talkModel.durations?.[0], speech: line(scene), speaker: script.data.speaker || 'nam' } : { duration: 5 }) }))
    edges.push(['compose-main', `scene-${n}`], [`scene-${n}`, `clip-${n}`], [`clip-${n}`, 'final'])
  })
  // mỗi dòng lời đọc ứng với một clip
  const voice = talkModel ? '' : script.data.scenes.map(line).join('\n')
  nodes.push(newNode('final', 'merge', 0, { label: 'Video hoàn chỉnh', script: voice, enable_sub: true }))
  const wires = edges.map(([source, target]) => ({ id: `${source}-${target}`, source, target }))
  return { nodes: arrange(nodes, wires), edges: wires }
}

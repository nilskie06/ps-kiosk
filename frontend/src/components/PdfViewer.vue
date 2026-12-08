<template>
  <div class="pdf-viewer" :class="fit">
    <div ref="box" class="pdf-box">
      <canvas v-show="status === 'ready'" ref="canvas" role="img" :aria-label="`Page ${page} of ${total}`"></canvas>
      <p v-if="status === 'loading'" class="muted" role="status">Loading preview…</p>
      <p v-if="status === 'error'" class="muted" role="alert">This PDF could not be displayed</p>
    </div>

    <div v-if="total > 1" class="pager">
      <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" aria-label="Previous page" :disabled="page <= 1" @click="page--">
        <Icon name="arrow-left" :size="18" />
      </button>
      <span>Page {{ page }} of {{ total }}</span>
      <button class="kiosk-btn kiosk-btn-secondary kiosk-btn-sm" aria-label="Next page" :disabled="page >= total" @click="page++">
        <Icon name="arrow-right" :size="18" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
// Draws PDF pages onto a canvas, so it does not depend on the browser having
// (or allowing) a built-in PDF viewer.
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import workerUrl from 'pdfjs-dist/legacy/build/pdf.worker.min.mjs?url'

const props = withDefaults(defineProps<{ file: File; fit?: 'page' | 'width' }>(), { fit: 'page' })

const box = ref<HTMLDivElement>()
const canvas = ref<HTMLCanvasElement>()
const status = ref<'loading' | 'ready' | 'error'>('loading')
const page = ref(1)
const total = ref(0)

let loadingTask: any = null
let doc: any = null
let renderTask: any = null
let observer: ResizeObserver | null = null
let drawnWidth = 0
let drawCount = 0
let gone = false

const draw = async () => {
  if (!doc || !box.value || !canvas.value) return
  const current = ++drawCount
  renderTask?.cancel()
  try {
    const pdfPage = await doc.getPage(page.value)
    if (current !== drawCount) return

    const { clientWidth, clientHeight } = box.value
    drawnWidth = clientWidth
    const natural = pdfPage.getViewport({ scale: 1 })
    const widthScale = clientWidth / natural.width
    const scale = props.fit === 'width' ? widthScale : Math.min(widthScale, clientHeight / natural.height)
    const sharpness = Math.min(window.devicePixelRatio || 1, 2)
    const viewport = pdfPage.getViewport({ scale: scale * sharpness })

    canvas.value.width = Math.floor(viewport.width)
    canvas.value.height = Math.floor(viewport.height)
    canvas.value.style.width = `${Math.floor(viewport.width / sharpness)}px`
    canvas.value.style.height = `${Math.floor(viewport.height / sharpness)}px`

    renderTask = pdfPage.render({ canvasContext: canvas.value.getContext('2d')!, viewport })
    await renderTask.promise
    status.value = 'ready'
  } catch (err: any) {
    if (err?.name === 'RenderingCancelledException' || current !== drawCount) return
    console.error('Failed to draw PDF page', err)
    status.value = 'error'
  }
}

onMounted(async () => {
  try {
    const pdfjs = await import('pdfjs-dist/legacy/build/pdf.mjs')
    pdfjs.GlobalWorkerOptions.workerSrc = workerUrl
    const data = await props.file.arrayBuffer()
    if (gone) return
    loadingTask = pdfjs.getDocument({
      data,
      isEvalSupported: false, // the file comes from the public
      cMapUrl: '/pdfjs/cmaps/',
      cMapPacked: true,
      standardFontDataUrl: '/pdfjs/standard_fonts/'
    })
    doc = await loadingTask.promise
    total.value = doc.numPages
    await draw()

    observer = new ResizeObserver(() => {
      if (box.value && box.value.clientWidth !== drawnWidth) draw()
    })
    if (box.value) observer.observe(box.value)
  } catch (err) {
    if (gone) return
    console.error('Failed to open PDF', err)
    status.value = 'error'
  }
})

watch(page, () => {
  box.value?.scrollTo(0, 0)
  draw()
})

onBeforeUnmount(() => {
  gone = true
  observer?.disconnect()
  renderTask?.cancel()
  loadingTask?.destroy()
})
</script>

<style scoped>
.pdf-viewer { display: flex; flex-direction: column; gap: 0.5rem; width: 100%; min-height: 0; }
.pdf-box { display: flex; justify-content: center; align-items: center; min-width: 0; }
.page .pdf-box { height: clamp(320px, 58vh, 640px); overflow: hidden; }
.width { flex: 1; }
.width .pdf-box { flex: 1; min-height: 0; overflow: auto; align-items: safe center; scrollbar-gutter: stable; }
canvas { display: block; background: #fff; box-shadow: var(--shadow-md); }
.pager { display: flex; justify-content: center; align-items: center; gap: 1rem; padding-bottom: 0.5rem; font-weight: 600; }
</style>

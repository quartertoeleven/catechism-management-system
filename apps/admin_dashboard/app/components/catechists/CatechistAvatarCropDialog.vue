<script setup lang="ts">
import {
  AVATAR_BACKGROUND_COLOR,
  AVATAR_JPEG_MEDIA_TYPE,
  AVATAR_JPEG_QUALITY,
  AVATAR_MAX_ZOOM,
  AVATAR_MIN_ZOOM,
  AVATAR_OUTPUT_SIZE,
  AVATAR_ZOOM_STEP
} from '~/utils/catechist-avatar'

interface AvatarImageResource {
  source: CanvasImageSource
  width: number
  height: number
  release: () => void
}

interface PointerPoint {
  x: number
  y: number
}

const props = withDefaults(defineProps<{
  file: File | null
  uploading?: boolean
}>(), {
  uploading: false
})

const emit = defineEmits<{
  confirm: [blob: Blob]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const previewCanvas = ref<HTMLCanvasElement | null>(null)
const viewport = ref<HTMLDivElement | null>(null)
const imageResource = shallowRef<AvatarImageResource | null>(null)
const decoding = ref(false)
const decodeError = ref(false)
const exporting = ref(false)
const zoom = ref(AVATAR_MIN_ZOOM)
const offsetX = ref(0)
const offsetY = ref(0)

const pointers = new Map<number, PointerPoint>()
let pinchDistance: number | null = null
let decodeRequestId = 0

const busy = computed(() => props.uploading || exporting.value)
const canInteract = computed(() => (
  !busy.value && !decoding.value && imageResource.value !== null
))
const zoomPercent = computed(() => Math.round(zoom.value * 100))
const confirmDisabled = computed(() => (
  busy.value
  || decoding.value
  || decodeError.value
  || imageResource.value === null
))

function releaseImage(): void {
  const current = imageResource.value
  imageResource.value = null
  current?.release()
}

async function decodeFile(file: File): Promise<AvatarImageResource> {
  if (typeof createImageBitmap === 'function') {
    try {
      const bitmap = await createImageBitmap(file, {
        imageOrientation: 'from-image'
      })
      return {
        source: bitmap,
        width: bitmap.width,
        height: bitmap.height,
        release: () => bitmap.close()
      }
    } catch {
      // Fall back to an <img> element below.
    }
  }

  const objectUrl = URL.createObjectURL(file)
  try {
    const image = new Image()
    image.decoding = 'async'
    await new Promise<void>((resolve, reject) => {
      image.onload = () => resolve()
      image.onerror = () => reject(new Error('image_decode_failed'))
      image.src = objectUrl
    })
    if (!image.naturalWidth || !image.naturalHeight) {
      throw new Error('image_decode_failed')
    }
    return {
      source: image,
      width: image.naturalWidth,
      height: image.naturalHeight,
      release: () => URL.revokeObjectURL(objectUrl)
    }
  } catch (error) {
    URL.revokeObjectURL(objectUrl)
    throw error
  }
}

function clampOffsets(): void {
  const image = imageResource.value
  if (!image) {
    offsetX.value = 0
    offsetY.value = 0
    return
  }

  const baseScale = Math.max(
    AVATAR_OUTPUT_SIZE / image.width,
    AVATAR_OUTPUT_SIZE / image.height
  )
  const scale = baseScale * zoom.value
  const maxOffsetX = Math.max(0, (image.width * scale - AVATAR_OUTPUT_SIZE) / 2)
  const maxOffsetY = Math.max(0, (image.height * scale - AVATAR_OUTPUT_SIZE) / 2)

  offsetX.value = Math.min(maxOffsetX, Math.max(-maxOffsetX, offsetX.value))
  offsetY.value = Math.min(maxOffsetY, Math.max(-maxOffsetY, offsetY.value))
}

function drawAvatar(
  context: CanvasRenderingContext2D,
  image: AvatarImageResource
): void {
  const baseScale = Math.max(
    AVATAR_OUTPUT_SIZE / image.width,
    AVATAR_OUTPUT_SIZE / image.height
  )
  const scale = baseScale * zoom.value
  const drawWidth = image.width * scale
  const drawHeight = image.height * scale

  context.save()
  context.fillStyle = AVATAR_BACKGROUND_COLOR
  context.fillRect(0, 0, AVATAR_OUTPUT_SIZE, AVATAR_OUTPUT_SIZE)
  context.imageSmoothingEnabled = true
  context.imageSmoothingQuality = 'high'
  context.drawImage(
    image.source,
    (AVATAR_OUTPUT_SIZE - drawWidth) / 2 + offsetX.value,
    (AVATAR_OUTPUT_SIZE - drawHeight) / 2 + offsetY.value,
    drawWidth,
    drawHeight
  )
  context.restore()
}

function drawPreview(): void {
  const canvas = previewCanvas.value
  const image = imageResource.value
  if (!canvas || !image) {
    return
  }
  const context = canvas.getContext('2d')
  if (!context) {
    return
  }
  drawAvatar(context, image)
}

async function loadFile(file: File): Promise<void> {
  const requestId = ++decodeRequestId
  releaseImage()
  decoding.value = true
  decodeError.value = false
  zoom.value = AVATAR_MIN_ZOOM
  offsetX.value = 0
  offsetY.value = 0

  try {
    const resource = await decodeFile(file)
    if (requestId !== decodeRequestId) {
      resource.release()
      return
    }
    if (!open.value) {
      resource.release()
      decoding.value = false
      return
    }
    imageResource.value = resource
    decoding.value = false
  } catch {
    if (requestId !== decodeRequestId) {
      return
    }
    decoding.value = false
    decodeError.value = true
  }
}

watch(
  [open, () => props.file],
  ([isOpen, file]) => {
    if (!isOpen) {
      decodeRequestId += 1
      releaseImage()
      decoding.value = false
      decodeError.value = false
      pointers.clear()
      pinchDistance = null
      return
    }

    if (file) {
      void loadFile(file)
      return
    }

    releaseImage()
    decoding.value = false
    decodeError.value = true
  },
  { immediate: true }
)

watch(zoom, () => {
  clampOffsets()
})

watchEffect(() => {
  drawPreview()
}, { flush: 'post' })

onScopeDispose(() => {
  decodeRequestId += 1
  releaseImage()
})

function zoomTo(nextZoom: number): void {
  zoom.value = Math.min(
    AVATAR_MAX_ZOOM,
    Math.max(AVATAR_MIN_ZOOM, nextZoom)
  )
}

function onWheel(event: WheelEvent): void {
  if (!canInteract.value) {
    return
  }
  zoomTo(zoom.value * Math.exp(-event.deltaY * 0.0015))
}

function distanceBetweenPointers(): number {
  const points = Array.from(pointers.values())
  if (points.length < 2) {
    return 0
  }
  return Math.hypot(
    points[0]!.x - points[1]!.x,
    points[0]!.y - points[1]!.y
  )
}

function onPointerDown(event: PointerEvent): void {
  if (!canInteract.value) {
    return
  }
  if (event.pointerType === 'mouse' && event.button !== 0) {
    return
  }
  event.preventDefault()
  viewport.value?.setPointerCapture(event.pointerId)
  pointers.set(event.pointerId, {
    x: event.clientX,
    y: event.clientY
  })
  if (pointers.size === 2) {
    pinchDistance = distanceBetweenPointers()
  }
}

function onPointerMove(event: PointerEvent): void {
  const previous = pointers.get(event.pointerId)
  if (!previous || !imageResource.value || busy.value) {
    return
  }

  const next = {
    x: event.clientX,
    y: event.clientY
  }

  if (pointers.size >= 2) {
    pointers.set(event.pointerId, next)
    const nextDistance = distanceBetweenPointers()
    if (pinchDistance !== null && pinchDistance > 0 && nextDistance > 0) {
      zoomTo(zoom.value * (nextDistance / pinchDistance))
    }
    pinchDistance = nextDistance
    return
  }

  pointers.set(event.pointerId, next)
  const rect = viewport.value?.getBoundingClientRect()
  if (!rect || rect.width <= 0) {
    return
  }

  const ratio = AVATAR_OUTPUT_SIZE / rect.width
  offsetX.value += (next.x - previous.x) * ratio
  offsetY.value += (next.y - previous.y) * ratio
  clampOffsets()
}

function onPointerEnd(event: PointerEvent): void {
  if (!pointers.has(event.pointerId)) {
    return
  }
  pointers.delete(event.pointerId)
  if (pointers.size < 2) {
    pinchDistance = null
  }
}

function renderAvatarBlob(): Promise<Blob> {
  return new Promise((resolve, reject) => {
    const image = imageResource.value
    if (!image) {
      reject(new Error('image_not_loaded'))
      return
    }

    const canvas = document.createElement('canvas')
    canvas.width = AVATAR_OUTPUT_SIZE
    canvas.height = AVATAR_OUTPUT_SIZE
    const context = canvas.getContext('2d')
    if (!context) {
      reject(new Error('canvas_context_unavailable'))
      return
    }

    drawAvatar(context, image)
    canvas.toBlob(
      (blob) => {
        if (!blob) {
          reject(new Error('avatar_encode_failed'))
          return
        }
        resolve(blob)
      },
      AVATAR_JPEG_MEDIA_TYPE,
      AVATAR_JPEG_QUALITY
    )
  })
}

async function onConfirm(): Promise<void> {
  if (confirmDisabled.value) {
    return
  }

  exporting.value = true
  try {
    const blob = await renderAvatarBlob()
    emit('confirm', blob)
  } catch {
    toast.add({
      title: t('dictionary.catechists.profile.avatar.crop.encodeError'),
      color: 'error'
    })
  } finally {
    exporting.value = false
  }
}

function closeDialog(): void {
  if (busy.value) {
    return
  }
  open.value = false
}
</script>

<template>
  <UModal
    v-model:open="open"
    :title="t('dictionary.catechists.profile.avatar.crop.title')"
    :dismissible="!busy"
    :close="!busy"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{ t('dictionary.catechists.profile.avatar.crop.description') }}
        </p>

        <UAlert
          v-if="decodeError"
          color="error"
          variant="subtle"
          :title="t('dictionary.catechists.profile.avatar.crop.decodeError')"
        />

        <template v-else>
          <div
            ref="viewport"
            class="relative mx-auto aspect-square w-full max-w-64 touch-none overflow-hidden rounded-full border border-default bg-elevated select-none"
            :class="canInteract ? 'cursor-grab active:cursor-grabbing' : ''"
            @pointerdown="onPointerDown"
            @pointermove="onPointerMove"
            @pointerup="onPointerEnd"
            @pointercancel="onPointerEnd"
            @lostpointercapture="onPointerEnd"
            @wheel.prevent="onWheel"
          >
            <canvas
              ref="previewCanvas"
              :width="AVATAR_OUTPUT_SIZE"
              :height="AVATAR_OUTPUT_SIZE"
              role="img"
              :aria-label="t('dictionary.catechists.profile.avatar.crop.previewAlt')"
              class="size-full"
            />
            <div
              v-if="decoding"
              class="absolute inset-0 flex items-center justify-center bg-default/70"
            >
              <UIcon
                name="i-lucide-loader-circle"
                class="size-6 animate-spin text-muted"
              />
              <span class="sr-only">
                {{ t('dictionary.catechists.profile.avatar.crop.loading') }}
              </span>
            </div>
          </div>

          <div class="space-y-2">
            <div class="flex items-center justify-between gap-2 text-sm">
              <span class="font-medium text-highlighted">
                {{ t('dictionary.catechists.profile.avatar.crop.zoom') }}
              </span>
              <span class="text-muted tabular-nums">
                {{ zoomPercent }}%
              </span>
            </div>
            <USlider
              v-model="zoom"
              :min="AVATAR_MIN_ZOOM"
              :max="AVATAR_MAX_ZOOM"
              :step="AVATAR_ZOOM_STEP"
              :disabled="!canInteract"
              :aria-label="t('dictionary.catechists.profile.avatar.crop.zoom')"
            />
          </div>
        </template>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.catechists.profile.avatar.crop.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="busy"
          @click="closeDialog"
        />
        <UButton
          :label="t('dictionary.catechists.profile.avatar.crop.confirm')"
          color="primary"
          variant="solid"
          :loading="busy"
          :disabled="confirmDisabled"
          @click="onConfirm"
        />
      </div>
    </template>
  </UModal>
</template>

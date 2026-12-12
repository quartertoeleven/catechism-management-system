<script setup lang="ts">
import {
  generateSuggestedColors,
  normalizeHexColor
} from '~/utils/color'

const model = defineModel<string>({ default: '' })

withDefaults(defineProps<{
  disabled?: boolean
}>(), {
  disabled: false
})

const { t } = useI18n()

const DEFAULT_PICKER_COLOR = '#FFFFFF'

const open = ref(false)
const pickerColor = ref(DEFAULT_PICKER_COLOR)
const pickerTouched = ref(false)
const suggestedColors = ref(generateSuggestedColors())

const SUGGESTED_COLUMNS = 5
const MAX_REFRESH_ATTEMPTS = 10

const suggestedColorRows = computed(() => {
  const rows: string[][] = []
  for (
    let index = 0;
    index < suggestedColors.value.length;
    index += SUGGESTED_COLUMNS
  ) {
    rows.push(
      suggestedColors.value.slice(index, index + SUGGESTED_COLUMNS)
    )
  }
  return rows
})

function refreshSuggestedColors() {
  const previous = new Set(suggestedColors.value)
  let next = generateSuggestedColors()
  let attempts = 0

  while (
    next.some(color => previous.has(color))
    && attempts < MAX_REFRESH_ATTEMPTS
  ) {
    attempts += 1
    next = generateSuggestedColors()
  }

  suggestedColors.value = next
}

const selectedColor = computed(() => normalizeHexColor(model.value))
const hasColor = computed(() => selectedColor.value !== undefined)

function isSelected(color: string): boolean {
  return selectedColor.value === color
}

function selectColor(color: string) {
  model.value = color
  pickerColor.value = color
}

function clearColor() {
  pickerTouched.value = false
  model.value = ''
  open.value = false
}

function onPickerUpdate(value: string | undefined) {
  pickerColor.value = value ?? DEFAULT_PICKER_COLOR

  if (pickerTouched.value) {
    model.value = pickerColor.value
  }
}

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  pickerTouched.value = false
  pickerColor.value = selectedColor.value ?? DEFAULT_PICKER_COLOR
})
</script>

<template>
  <UPopover v-model:open="open">
    <UButton
      color="neutral"
      variant="outline"
      class="w-full justify-start"
      :disabled="disabled"
    >
      <template #leading>
        <span
          class="size-4 rounded-full border border-default"
          :style="{ backgroundColor: selectedColor }"
        />
      </template>
      {{ selectedColor ?? t('common.colorPicker.noColor') }}
    </UButton>

    <template #content>
      <div class="w-52 space-y-2 p-2">
        <div class="space-y-1.5">
          <div class="flex items-center justify-between">
            <p class="text-xs font-medium text-muted">
              {{ t('common.colorPicker.suggested') }}
            </p>

            <UButton
              icon="i-lucide-refresh-cw"
              color="neutral"
              variant="ghost"
              size="xs"
              square
              :aria-label="t('common.colorPicker.refreshSuggested')"
              :disabled="disabled"
              @click="refreshSuggestedColors"
            />
          </div>

          <div class="flex flex-col gap-1">
            <div
              v-for="(row, rowIndex) in suggestedColorRows"
              :key="rowIndex"
              class="flex justify-between gap-1"
            >
              <button
                v-for="color in row"
                :key="color"
                type="button"
                class="size-6 shrink-0 rounded-full border border-default transition hover:scale-110 focus-visible:ring-2 focus-visible:ring-primary"
                :class="{ 'ring-2 ring-primary': isSelected(color) }"
                :style="{ backgroundColor: color }"
                :aria-label="t('common.colorPicker.selectColor', { color })"
                :disabled="disabled"
                @click="selectColor(color)"
              />
            </div>
          </div>
        </div>

        <USeparator />

        <div
          class="mx-auto w-fit"
          @pointerdown.capture="pickerTouched = true"
        >
          <UColorPicker
            :model-value="pickerColor"
            format="hex"
            size="sm"
            :disabled="disabled"
            @update:model-value="onPickerUpdate"
          />
        </div>

        <USeparator />

        <UButton
          :label="t('common.colorPicker.clear')"
          icon="i-lucide-eraser"
          color="neutral"
          variant="subtle"
          size="sm"
          class="w-full justify-center"
          :disabled="disabled || !hasColor"
          @click="clearColor"
        />
      </div>
    </template>
  </UPopover>
</template>

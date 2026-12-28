<script setup lang="ts">
import { BASE_COLORS, type ThemePresetDoc } from '~/utils/theme/types'

const { t } = useI18n()
const { presets, activePresetId, applyPreset, resetTheme } = useThemePreset()

function swatchColor(doc: ThemePresetDoc, alias: 'primary' | 'neutral', shade: 400 | 500): string {
  if (alias === 'primary' && doc.blackAsPrimary) {
    return shade === 500 ? 'black' : 'white'
  }
  const palette = doc.colors?.[alias] ?? BASE_COLORS[alias]
  const customShade = doc.palettes?.[palette]?.shades?.[shade]
  if (customShade) {
    return customShade
  }
  return `var(--color-${palette}-${shade})`
}
</script>

<template>
  <section class="space-y-4">
    <div class="flex flex-wrap items-start justify-between gap-3">
      <div class="space-y-1">
        <h2 class="text-base font-semibold text-highlighted">
          {{ t('systemConfiguration.theme.title') }}
        </h2>
        <p class="text-sm text-muted">
          {{ t('systemConfiguration.theme.description') }}
        </p>
      </div>

      <UButton
        icon="i-lucide-rotate-ccw"
        color="neutral"
        variant="outline"
        :label="t('systemConfiguration.theme.reset')"
        :disabled="activePresetId === 'default'"
        @click="resetTheme"
      />
    </div>

    <div class="grid gap-3 sm:grid-cols-2">
      <button
        v-for="preset in presets"
        :key="preset.id"
        type="button"
        :aria-pressed="activePresetId === preset.id"
        class="group relative flex flex-col gap-3 rounded-lg border p-4 text-left transition hover:bg-elevated/50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        :class="activePresetId === preset.id
          ? 'border-primary bg-primary/5 ring-1 ring-primary'
          : 'border-default bg-default'"
        @click="applyPreset(preset.id)"
      >
        <div class="flex items-center justify-between gap-2">
          <div class="flex items-center gap-1.5">
            <span
              class="size-6 rounded-full border border-default shadow-sm"
              :style="{ backgroundColor: swatchColor(preset.doc, 'primary', 500) }"
            />
            <span
              class="size-6 rounded-full border border-default shadow-sm"
              :style="{ backgroundColor: swatchColor(preset.doc, 'neutral', 500) }"
            />
          </div>

          <span
            v-if="activePresetId === preset.id"
            class="inline-flex items-center gap-1 text-xs font-medium text-primary"
          >
            <UIcon name="i-lucide-check" class="size-3.5" />
            {{ t('systemConfiguration.theme.selected') }}
          </span>
        </div>

        <div class="space-y-1">
          <h3 class="text-sm font-semibold text-highlighted">
            {{ preset.name }}
          </h3>
          <p class="text-xs leading-relaxed text-muted">
            {{ preset.description }}
          </p>
        </div>
      </button>
    </div>
  </section>
</template>

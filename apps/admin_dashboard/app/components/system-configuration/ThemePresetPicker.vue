<script setup lang="ts">
import { BASE_COLORS, type ThemePresetDoc } from '~/utils/theme/types'
import {
  CUSTOM_PRESET_ID,
  DEFAULT_RADIUS,
  FONT_FAMILIES,
  NEUTRAL_PALETTES,
  PRIMARY_PALETTES,
  RADIUS_VALUES,
  paletteSwatchColor,
  type ThemeRadiusValue
} from '~/utils/theme/options'

interface PresetOption {
  value: string
  name: string
  description: string
  doc: ThemePresetDoc
}

interface ValueOption<TValue extends string | number = string> {
  value: TValue
  label: string
  icon?: string
}

const { t } = useI18n()
const colorMode = useColorMode()
const { presets, activePresetId, customization, selectPreset, updateCustomization } = useThemePreset()

const presetItems = computed<PresetOption[]>(() => presets.map(preset => ({
  value: preset.id,
  name: preset.name,
  description: preset.description,
  doc: preset.doc
})))

const isCustom = computed(() => activePresetId.value === CUSTOM_PRESET_ID)
const activePresetOption = computed(() => presetItems.value.find(item => item.value === activePresetId.value))

const selectedName = computed(() => isCustom.value
  ? t('systemConfiguration.theme.options.custom')
  : (activePresetOption.value?.name ?? ''))
const selectedDescription = computed(() => isCustom.value
  ? t('systemConfiguration.theme.options.customDescription')
  : (activePresetOption.value?.description ?? ''))

const colorModeItems = computed<ValueOption[]>(() => [
  { value: 'light', label: t('systemConfiguration.theme.options.light'), icon: 'i-lucide-sun' },
  { value: 'dark', label: t('systemConfiguration.theme.options.dark'), icon: 'i-lucide-moon' },
  { value: 'system', label: t('systemConfiguration.theme.options.system'), icon: 'i-lucide-monitor' }
])

const colorModeValue = computed({
  get: () => {
    if (colorMode.preference === 'light' || colorMode.preference === 'dark' || colorMode.preference === 'system') {
      return colorMode.preference
    }
    return colorMode.value === 'dark' ? 'dark' : 'light'
  },
  set: (value: string) => {
    if (value === 'light' || value === 'dark' || value === 'system') {
      colorMode.preference = value
    }
  }
})

const primaryColorItems = computed<ValueOption[]>(() => PRIMARY_PALETTES.map(value => ({
  value,
  label: t(`systemConfiguration.theme.palette.${value}`)
})))
const neutralColorItems = computed<ValueOption[]>(() => NEUTRAL_PALETTES.map(value => ({
  value,
  label: t(`systemConfiguration.theme.palette.${value}`)
})))
const fontItems = computed<ValueOption[]>(() => FONT_FAMILIES.map(value => ({
  value,
  label: value
})))
const RADIUS_LABEL_KEYS: Record<number, string> = {
  0: 'square',
  0.125: 'verySmall',
  0.375: 'small',
  0.5: 'medium',
  0.625: 'large',
  0.75: 'veryLarge'
}

function radiusOptionLabel(value: ThemeRadiusValue): string {
  if (value === DEFAULT_RADIUS) {
    return t('systemConfiguration.theme.options.default')
  }
  const key = RADIUS_LABEL_KEYS[value]
  return key ? t(`systemConfiguration.theme.radius.${key}`) : `${value}rem`
}

const radiusItems = computed<ValueOption<ThemeRadiusValue>[]>(() => [
  { value: DEFAULT_RADIUS, label: radiusOptionLabel(DEFAULT_RADIUS) },
  ...RADIUS_VALUES.map(value => ({ value, label: radiusOptionLabel(value) }))
])

const primaryColor = computed({
  get: () => customization.value.primary,
  set: (value: string) => {
    if (typeof value === 'string') {
      updateCustomization({ primary: value })
    }
  }
})
const neutralColor = computed({
  get: () => customization.value.neutral,
  set: (value: string) => {
    if (typeof value === 'string') {
      updateCustomization({ neutral: value })
    }
  }
})
const fontFamily = computed({
  get: () => customization.value.fontFamily,
  set: (value: string) => {
    if (typeof value === 'string') {
      updateCustomization({ fontFamily: value })
    }
  }
})
const radius = computed({
  get: () => customization.value.radius,
  set: (value: ThemeRadiusValue) => {
    if (value === DEFAULT_RADIUS || typeof value === 'number') {
      updateCustomization({ radius: value })
    }
  }
})

function presetOption(item: unknown): PresetOption | undefined {
  return item as PresetOption | undefined
}

function valueOption<TValue extends string | number>(item: unknown): ValueOption<TValue> | undefined {
  return item as ValueOption<TValue> | undefined
}

function swatchColor(doc: ThemePresetDoc, alias: 'primary' | 'neutral', shade: 400 | 500): string {
  if (alias === 'primary' && doc.blackAsPrimary) {
    return shade === 500 ? 'black' : 'white'
  }
  const palette = doc.colors?.[alias] ?? BASE_COLORS[alias]
  const customShade = doc.palettes?.[palette]?.shades?.[shade]
  if (customShade) {
    return customShade
  }
  return paletteSwatchColor(palette, shade)
}

function selectedSwatch(alias: 'primary' | 'neutral', shade: 400 | 500): string {
  if (!isCustom.value && activePresetOption.value) {
    return swatchColor(activePresetOption.value.doc, alias, shade)
  }
  const palette = alias === 'primary' ? customization.value.primary : customization.value.neutral
  return paletteSwatchColor(palette, shade)
}

function paletteLabel(item: unknown, fallback: string): string {
  return valueOption(item)?.label ?? (fallback ? t(`systemConfiguration.theme.palette.${fallback}`) : '')
}

function paletteValue(item: unknown, fallback: string): string {
  return valueOption<string>(item)?.value ?? fallback
}

function fontValue(item: unknown, fallback: string): string {
  return valueOption<string>(item)?.value ?? fallback
}

function colorModeLabel(item: unknown): string {
  const option = valueOption<string>(item)
  if (option?.label) {
    return option.label
  }
  if (colorModeValue.value === 'dark') {
    return t('systemConfiguration.theme.options.dark')
  }
  if (colorModeValue.value === 'system') {
    return t('systemConfiguration.theme.options.system')
  }
  return t('systemConfiguration.theme.options.light')
}

function colorModeIcon(item: unknown): string {
  const option = valueOption<string>(item)
  if (option?.icon) {
    return option.icon
  }
  if (colorModeValue.value === 'dark') {
    return 'i-lucide-moon'
  }
  if (colorModeValue.value === 'system') {
    return 'i-lucide-monitor'
  }
  return 'i-lucide-sun'
}

function radiusLabel(item: unknown, fallback: ThemeRadiusValue): string {
  return valueOption<ThemeRadiusValue>(item)?.label ?? radiusOptionLabel(fallback)
}

function onSelectPreset(value: unknown): void {
  if (typeof value === 'string' && value !== CUSTOM_PRESET_ID) {
    selectPreset(value)
  }
}
</script>

<template>
  <section class="space-y-4">
    <UPageCard
      :title="t('systemConfiguration.theme.title')"
      :description="t('systemConfiguration.theme.description')"
      variant="naked"
    />

    <UPageCard variant="subtle" :ui="{ container: 'divide-y divide-default' }">
      <UFormField
        :label="t('systemConfiguration.theme.fields.colorMode')"
        :description="t('systemConfiguration.theme.fieldDescriptions.colorMode')"
        class="flex items-center justify-between gap-2 not-last:pb-4"
      >
        <USelectMenu
          v-model="colorModeValue"
          :items="colorModeItems"
          value-key="value"
          label-key="label"
          :search-input="false"
          :clear="false"
          class="w-48 shrink-0 sm:w-56"
        >
          <template #default="{ item, ui }">
            <span data-slot="value" :class="[ui.value(), 'flex items-center gap-2']">
              <UIcon :name="colorModeIcon(item)" class="size-4 shrink-0 text-dimmed" />
              <span class="truncate">{{ colorModeLabel(item) }}</span>
            </span>
          </template>
        </USelectMenu>
      </UFormField>

      <UFormField
        :label="t('systemConfiguration.theme.fields.preset')"
        :description="t('systemConfiguration.theme.fieldDescriptions.preset')"
        class="flex items-center justify-between gap-2 not-last:pb-4"
      >
        <USelectMenu
          :model-value="activePresetId"
          :items="presetItems"
          value-key="value"
          label-key="name"
          :search-input="false"
          :clear="false"
          class="w-48 shrink-0 sm:w-80"
          :ui="{
            content: 'w-(--reka-combobox-trigger-width) min-w-80 max-h-[min(28rem,var(--reka-combobox-content-available-height,28rem))]',
            item: 'p-0 rounded-lg',
            itemWrapper: 'w-full'
          }"
          @update:model-value="onSelectPreset"
        >
          <template #default="{ ui }">
            <span data-slot="value" :class="[ui.value(), 'flex min-w-0 flex-1 items-center gap-2.5']">
              <span class="flex shrink-0 items-center gap-1">
                <span
                  class="size-5 rounded-full border border-default shadow-sm"
                  :style="{ backgroundColor: selectedSwatch('primary', 500) }"
                />
                <span
                  class="size-5 rounded-full border border-default shadow-sm"
                  :style="{ backgroundColor: selectedSwatch('neutral', 500) }"
                />
              </span>
              <span class="flex min-w-0 flex-1 flex-col text-left">
                <span class="truncate text-sm font-semibold text-highlighted">
                  {{ selectedName }}
                </span>
                <span class="truncate text-xs text-muted">
                  {{ selectedDescription }}
                </span>
              </span>
            </span>
          </template>

          <template #item="{ item }">
            <div
              class="flex w-full flex-col gap-3 rounded-lg p-3 text-left transition"
              :class="activePresetId === presetOption(item)?.value
                ? 'bg-primary/5'
                : 'bg-transparent'"
            >
              <div class="flex items-center justify-between gap-2">
                <div class="flex items-center gap-1.5">
                  <span
                    class="size-6 rounded-full border border-default shadow-sm"
                    :style="{ backgroundColor: swatchColor(presetOption(item)!.doc, 'primary', 500) }"
                  />
                  <span
                    class="size-6 rounded-full border border-default shadow-sm"
                    :style="{ backgroundColor: swatchColor(presetOption(item)!.doc, 'neutral', 500) }"
                  />
                </div>

                <span
                  v-if="activePresetId === presetOption(item)?.value"
                  class="inline-flex items-center gap-1 text-xs font-medium text-primary"
                >
                  <UIcon name="i-lucide-check" class="size-3.5" />
                  {{ t('systemConfiguration.theme.selected') }}
                </span>
              </div>

              <div class="space-y-1">
                <h3 class="text-sm font-semibold text-highlighted">
                  {{ presetOption(item)?.name }}
                </h3>
                <p class="text-xs leading-relaxed text-muted">
                  {{ presetOption(item)?.description }}
                </p>
              </div>
            </div>
          </template>
        </USelectMenu>
      </UFormField>
    </UPageCard>

    <div class="space-y-4">
      <UPageCard
        :title="t('systemConfiguration.theme.customization.title')"
        :description="t('systemConfiguration.theme.customization.description')"
        variant="naked"
      />

      <UPageCard variant="subtle" :ui="{ container: 'divide-y divide-default' }">
        <UFormField
          :label="t('systemConfiguration.theme.fields.primaryColor')"
          :description="t('systemConfiguration.theme.fieldDescriptions.primaryColor')"
          class="flex items-center justify-between gap-2 not-last:pb-4"
        >
          <USelectMenu
            v-model="primaryColor"
            :items="primaryColorItems"
            value-key="value"
            label-key="label"
            :search-input="false"
            :clear="false"
            class="w-48 shrink-0 sm:w-56"
          >
            <template #default="{ item, ui }">
              <span data-slot="value" :class="[ui.value(), 'flex items-center gap-2']">
                <span
                  class="size-3 shrink-0 rounded-full border border-default"
                  :style="{ backgroundColor: paletteSwatchColor(paletteValue(item, primaryColor)) }"
                />
                <span class="truncate">{{ paletteLabel(item, primaryColor) }}</span>
              </span>
            </template>

            <template #item-label="{ item }">
              <span class="flex items-center gap-2">
                <span
                  class="size-3 shrink-0 rounded-full border border-default"
                  :style="{ backgroundColor: paletteSwatchColor(String(valueOption(item)?.value ?? '')) }"
                />
                <span>{{ paletteLabel(item, '') }}</span>
              </span>
            </template>
          </USelectMenu>
        </UFormField>

        <UFormField
          :label="t('systemConfiguration.theme.fields.neutralColor')"
          :description="t('systemConfiguration.theme.fieldDescriptions.neutralColor')"
          class="flex items-center justify-between gap-2 not-last:pb-4"
        >
          <USelectMenu
            v-model="neutralColor"
            :items="neutralColorItems"
            value-key="value"
            label-key="label"
            :search-input="false"
            :clear="false"
            class="w-48 shrink-0 sm:w-56"
          >
            <template #default="{ item, ui }">
              <span data-slot="value" :class="[ui.value(), 'flex items-center gap-2']">
                <span
                  class="size-3 shrink-0 rounded-full border border-default"
                  :style="{ backgroundColor: paletteSwatchColor(paletteValue(item, neutralColor)) }"
                />
                <span class="truncate">{{ paletteLabel(item, neutralColor) }}</span>
              </span>
            </template>

            <template #item-label="{ item }">
              <span class="flex items-center gap-2">
                <span
                  class="size-3 shrink-0 rounded-full border border-default"
                  :style="{ backgroundColor: paletteSwatchColor(String(valueOption(item)?.value ?? '')) }"
                />
                <span>{{ paletteLabel(item, '') }}</span>
              </span>
            </template>
          </USelectMenu>
        </UFormField>

        <UFormField
          :label="t('systemConfiguration.theme.fields.font')"
          :description="t('systemConfiguration.theme.fieldDescriptions.font')"
          class="flex items-center justify-between gap-2 not-last:pb-4"
        >
          <USelectMenu
            v-model="fontFamily"
            :items="fontItems"
            value-key="value"
            label-key="label"
            :search-input="false"
            :clear="false"
            class="w-48 shrink-0 sm:w-56"
          >
            <template #default="{ item, ui }">
              <span data-slot="value" :class="[ui.value(), 'truncate']">
                {{ fontValue(item, fontFamily) }}
              </span>
            </template>

            <template #item-label="{ item }">
              <span :style="{ fontFamily: `'${fontValue(item, '')}', sans-serif` }">
                {{ fontValue(item, '') }}
              </span>
            </template>
          </USelectMenu>
        </UFormField>

        <UFormField
          :label="t('systemConfiguration.theme.fields.radius')"
          :description="t('systemConfiguration.theme.fieldDescriptions.radius')"
          class="flex items-center justify-between gap-2 not-last:pb-4"
        >
          <USelectMenu
            v-model="radius"
            :items="radiusItems"
            value-key="value"
            label-key="label"
            :search-input="false"
            :clear="false"
            class="w-48 shrink-0 sm:w-56"
          >
            <template #default="{ item, ui }">
              <span data-slot="value" :class="ui.value()">
                {{ radiusLabel(item, radius) }}
              </span>
            </template>
          </USelectMenu>
        </UFormField>
      </UPageCard>
    </div>
  </section>
</template>

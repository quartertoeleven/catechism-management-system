import {
  BASE_COLORS,
  DEFAULT_PRESET_ID,
  allTouchedComponents,
  mergeUi,
  styleComponents,
  styleTokenShades,
  type ColorAlias,
  type ThemePresetDoc
} from '~/utils/theme/types'
import {
  CUSTOM_PRESET_ID,
  buildCustomDoc,
  customizationFromDoc,
  isValidCustomization,
  type ThemeCustomization
} from '~/utils/theme/options'
import { presets } from '~/utils/theme/presets'

export const THEME_PRESET_STORAGE_KEY = 'cms-theme-preset'
const THEME_PRESET_STYLE_ID = 'cms-theme-preset-style'
const THEME_PRESET_STORAGE_VERSION = 1
const COLOR_ALIASES: ColorAlias[] = ['primary', 'secondary', 'success', 'info', 'warning', 'error', 'neutral']
const SAFE_FONT_NAME = /^[\w\s-]+$/

interface StoredThemeState {
  version: number
  presetId: string
  basePresetId: string
  customization: ThemeCustomization
}

const touchedComponents = allTouchedComponents(presets)
const baseComponents = new Map<string, unknown>()
let componentsCaptured = false

function findPreset(id: string) {
  return presets.find(preset => preset.id === id)
}

function getDefaultPreset() {
  return findPreset(DEFAULT_PRESET_ID) ?? presets[0]!
}

function captureBaseComponents(appConfig: ReturnType<typeof useAppConfig>): void {
  if (componentsCaptured) {
    return
  }
  componentsCaptured = true
  for (const key of touchedComponents) {
    baseComponents.set(key, (appConfig.ui as Record<string, unknown>)[key])
  }
}

function fontFamily(name: string | undefined, fallback: string): string | undefined {
  if (!name || !SAFE_FONT_NAME.test(name)) {
    return undefined
  }
  return `'${name}', ${fallback}`
}

function buildPresetCss(doc: ThemePresetDoc): string {
  const rules: string[] = []

  const paletteVars = Object.entries(doc.palettes ?? {}).flatMap(([name, palette]) =>
    Object.entries(palette.shades).map(([shade, color]) => `--color-${name}-${shade}: ${color};`)
  )
  if (paletteVars.length) {
    rules.push(`:root { ${paletteVars.join(' ')} }`)
  }

  if (doc.radius !== undefined) {
    rules.push(`:root { --ui-radius: ${doc.radius}rem; }`)
  }

  if (doc.fontSize !== undefined) {
    rules.push(`html { font-size: ${doc.fontSize}px; }`)
  }

  const font = doc.font ?? {}
  const fontParts: string[] = []
  const sans = fontFamily(font.sans, 'sans-serif')
  if (sans) {
    fontParts.push(`--font-sans: ${sans};`)
  }
  const serif = fontFamily(font.serif, 'serif')
  if (serif) {
    fontParts.push(`--font-serif: ${serif};`)
  }
  const mono = fontFamily(font.mono, 'monospace')
  if (mono) {
    fontParts.push(`--font-mono: ${mono};`)
  }
  for (const step of ['normal', 'medium', 'semibold', 'bold'] as const) {
    const weight = font.weights?.[step]
    if (weight !== undefined) {
      fontParts.push(`--font-weight-${step}: ${weight};`)
    }
  }
  if (fontParts.length) {
    rules.push(`:root { ${fontParts.join(' ')} }`)
  }

  const bodyRules: string[] = []
  if (font.weights?.normal !== undefined) {
    bodyRules.push(`font-weight: ${font.weights.normal};`)
  }
  if (font.uppercase) {
    bodyRules.push('text-transform: uppercase;')
  }
  if (font.italic) {
    bodyRules.push('font-style: italic;')
  }
  if (font.letterSpacing !== undefined) {
    bodyRules.push(`letter-spacing: ${font.letterSpacing}em;`)
  }
  if (font.lineHeight !== undefined) {
    bodyRules.push(`line-height: ${font.lineHeight};`)
  }
  if (bodyRules.length) {
    rules.push(`body { ${bodyRules.join(' ')} }`)
  }

  const styleTokens = styleTokenShades(doc.style)
  const light: Record<string, string> = { ...styleTokens.light, ...doc.tokens?.light }
  const dark: Record<string, string> = { ...styleTokens.dark, ...doc.tokens?.dark }

  if (doc.blackAsPrimary) {
    light['--ui-primary'] = 'black'
    dark['--ui-primary'] = 'white'
  }

  if (Object.keys(light).length) {
    rules.push(`:root:not(.dark), .light { ${Object.entries(light).map(([key, value]) => `${key}: ${value};`).join(' ')} }`)
  }
  if (Object.keys(dark).length) {
    rules.push(`.dark { ${Object.entries(dark).map(([key, value]) => `${key}: ${value};`).join(' ')} }`)
  }

  return rules.join('\n')
}

function applyStyleTag(css: string): void {
  if (typeof document === 'undefined') {
    return
  }
  let style = document.getElementById(THEME_PRESET_STYLE_ID) as HTMLStyleElement | null
  if (!style) {
    style = document.createElement('style')
    style.id = THEME_PRESET_STYLE_ID
    document.head.appendChild(style)
  }
  style.textContent = css
}

function readStoredTheme(): StoredThemeState | string | null {
  if (typeof localStorage === 'undefined') {
    return null
  }
  const raw = localStorage.getItem(THEME_PRESET_STORAGE_KEY)
  if (!raw) {
    return null
  }
  try {
    return JSON.parse(raw) as StoredThemeState | string
  } catch {
    return raw
  }
}

export function useThemePreset() {
  const appConfig = useAppConfig()
  const activePresetId = useState<string>('theme-preset-id', () => DEFAULT_PRESET_ID)
  const basePresetId = useState<string>('theme-base-preset-id', () => DEFAULT_PRESET_ID)
  const customization = useState<ThemeCustomization>('theme-customization', () => customizationFromDoc(getDefaultPreset().doc))

  const activePreset = computed(() => findPreset(activePresetId.value))

  function applyDoc(doc: ThemePresetDoc): void {
    captureBaseComponents(appConfig)

    const ui = appConfig.ui as Record<string, unknown>
    const colors = ui.colors as Record<ColorAlias, string>
    for (const alias of COLOR_ALIASES) {
      colors[alias] = doc.colors?.[alias] ?? BASE_COLORS[alias]
    }

    const overrides = mergeUi(styleComponents(doc.style), doc.components)
    for (const key of touchedComponents) {
      const base = baseComponents.get(key)
      const override = overrides[key]
      if (override === undefined) {
        ui[key] = base
      } else {
        ui[key] = mergeUi({ [key]: base }, { [key]: override })[key]
      }
    }

    applyStyleTag(buildPresetCss(doc))
  }

  function persistTheme(): void {
    if (typeof localStorage === 'undefined') {
      return
    }
    const state: StoredThemeState = {
      version: THEME_PRESET_STORAGE_VERSION,
      presetId: activePresetId.value,
      basePresetId: basePresetId.value,
      customization: customization.value
    }
    localStorage.setItem(THEME_PRESET_STORAGE_KEY, JSON.stringify(state))
  }

  function selectPreset(id: string, options: { persist?: boolean } = {}): void {
    const preset = findPreset(id) ?? getDefaultPreset()
    applyDoc(preset.doc)
    activePresetId.value = preset.id
    basePresetId.value = preset.id
    customization.value = customizationFromDoc(preset.doc)

    if (options.persist !== false) {
      persistTheme()
    }
  }

  function applyCustom(baseId: string, nextCustomization: ThemeCustomization, options: { persist?: boolean } = {}): void {
    const basePreset = findPreset(baseId) ?? getDefaultPreset()
    const doc = buildCustomDoc(basePreset.doc, nextCustomization)
    applyDoc(doc)
    activePresetId.value = CUSTOM_PRESET_ID
    basePresetId.value = basePreset.id
    customization.value = nextCustomization

    if (options.persist !== false) {
      persistTheme()
    }
  }

  function updateCustomization(patch: Partial<ThemeCustomization>): void {
    const nextCustomization = { ...customization.value, ...patch }
    applyCustom(basePresetId.value, nextCustomization)
  }

  function resetTheme(): void {
    selectPreset(DEFAULT_PRESET_ID)
  }

  function initThemePreset(): void {
    const saved = readStoredTheme()

    if (!saved) {
      selectPreset(DEFAULT_PRESET_ID, { persist: false })
      return
    }

    if (typeof saved === 'string') {
      selectPreset(findPreset(saved) ? saved : DEFAULT_PRESET_ID, { persist: false })
      return
    }

    if (saved.version !== THEME_PRESET_STORAGE_VERSION || typeof saved.presetId !== 'string') {
      selectPreset(DEFAULT_PRESET_ID, { persist: false })
      return
    }

    if (saved.presetId === CUSTOM_PRESET_ID) {
      const basePreset = findPreset(saved.basePresetId) ?? getDefaultPreset()
      const nextCustomization = isValidCustomization(saved.customization)
        ? saved.customization
        : customizationFromDoc(basePreset.doc)
      applyCustom(basePreset.id, nextCustomization, { persist: false })
      return
    }

    selectPreset(findPreset(saved.presetId) ? saved.presetId : DEFAULT_PRESET_ID, { persist: false })
  }

  return {
    presets,
    activePresetId,
    basePresetId,
    activePreset,
    customization,
    selectPreset,
    updateCustomization,
    resetTheme,
    initThemePreset
  }
}

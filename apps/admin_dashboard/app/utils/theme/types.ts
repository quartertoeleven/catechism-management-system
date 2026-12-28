export type ColorAlias = 'primary' | 'secondary' | 'success' | 'info' | 'warning' | 'error' | 'neutral'

export type Shade = 50 | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 | 950

export type ShadeStop = 'white' | Shade | 'black'

export type DefaultVariant = 'default' | 'solid' | 'outline' | 'soft' | 'subtle' | 'ghost' | 'link' | 'none'

export type DefaultSize = 'default' | 'xs' | 'sm' | 'md' | 'lg' | 'xl'

export type DefaultColor = 'default' | 'primary' | 'secondary' | 'success' | 'info' | 'warning' | 'error' | 'neutral'

export type VariantGroup = 'buttons' | 'panels' | 'inputs'

export interface StyleOptions {
  defaults?: {
    variant?: DefaultVariant
    size?: DefaultSize
    variants?: Partial<Record<VariantGroup, DefaultVariant>>
    colors?: Partial<Record<VariantGroup, DefaultColor>>
  }
  tokenShades?: Record<string, { light?: ShadeStop, dark?: ShadeStop }>
}

export interface ThemeFont {
  sans?: string
  serif?: string
  mono?: string
  weights?: Partial<Record<'normal' | 'medium' | 'semibold' | 'bold', number>>
  uppercase?: boolean
  italic?: boolean
  letterSpacing?: number
  lineHeight?: number
}

export interface ThemePresetDoc {
  palettes?: Record<string, { shades: Partial<Record<Shade, string>> }>
  colors?: Partial<Record<ColorAlias, string>>
  blackAsPrimary?: boolean
  tokens?: {
    light?: Record<string, string>
    dark?: Record<string, string>
  }
  radius?: number
  fontSize?: number
  font?: ThemeFont
  style?: StyleOptions
  components?: Record<string, Record<string, unknown>>
}

export interface ThemePreset {
  id: string
  name: string
  description: string
  doc: ThemePresetDoc
}

export const DEFAULT_PRESET_ID = 'default'

export const BASE_COLORS: Record<ColorAlias, string> = {
  primary: 'blue',
  secondary: 'blue',
  success: 'green',
  info: 'blue',
  warning: 'yellow',
  error: 'red',
  neutral: 'zinc'
}

const SHADES: Shade[] = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]

const TOKEN_SHADE_TARGETS: Array<{
  token: string
  ramp: ColorAlias
  defaults: { light: ShadeStop, dark: ShadeStop }
}> = [
  { token: '--ui-primary', ramp: 'primary', defaults: { light: 500, dark: 400 } },
  { token: '--ui-secondary', ramp: 'secondary', defaults: { light: 500, dark: 400 } },
  { token: '--ui-success', ramp: 'success', defaults: { light: 500, dark: 400 } },
  { token: '--ui-info', ramp: 'info', defaults: { light: 500, dark: 400 } },
  { token: '--ui-warning', ramp: 'warning', defaults: { light: 500, dark: 400 } },
  { token: '--ui-error', ramp: 'error', defaults: { light: 500, dark: 400 } },
  { token: '--ui-bg', ramp: 'neutral', defaults: { light: 'white', dark: 900 } },
  { token: '--ui-bg-muted', ramp: 'neutral', defaults: { light: 50, dark: 800 } },
  { token: '--ui-bg-elevated', ramp: 'neutral', defaults: { light: 100, dark: 800 } },
  { token: '--ui-bg-accented', ramp: 'neutral', defaults: { light: 200, dark: 700 } },
  { token: '--ui-bg-inverted', ramp: 'neutral', defaults: { light: 900, dark: 'white' } },
  { token: '--ui-text-dimmed', ramp: 'neutral', defaults: { light: 400, dark: 500 } },
  { token: '--ui-text-muted', ramp: 'neutral', defaults: { light: 500, dark: 400 } },
  { token: '--ui-text-toned', ramp: 'neutral', defaults: { light: 600, dark: 300 } },
  { token: '--ui-text', ramp: 'neutral', defaults: { light: 700, dark: 200 } },
  { token: '--ui-text-highlighted', ramp: 'neutral', defaults: { light: 900, dark: 'white' } },
  { token: '--ui-text-inverted', ramp: 'neutral', defaults: { light: 'white', dark: 900 } },
  { token: '--ui-border', ramp: 'neutral', defaults: { light: 200, dark: 800 } },
  { token: '--ui-border-muted', ramp: 'neutral', defaults: { light: 200, dark: 700 } },
  { token: '--ui-border-accented', ramp: 'neutral', defaults: { light: 300, dark: 700 } },
  { token: '--ui-border-inverted', ramp: 'neutral', defaults: { light: 900, dark: 'white' } }
]

const FIELD_COMPONENTS = [
  'input',
  'select',
  'textarea',
  'selectMenu',
  'inputMenu',
  'inputNumber',
  'inputTags',
  'inputDate',
  'inputTime',
  'pinInput'
]

export const VARIANT_SUPPORT: Record<string, string[]> = {
  button: ['solid', 'outline', 'soft', 'subtle', 'ghost', 'link'],
  badge: ['solid', 'outline', 'soft', 'subtle'],
  alert: ['solid', 'outline', 'soft', 'subtle'],
  card: ['solid', 'outline', 'soft', 'subtle'],
  empty: ['solid', 'outline', 'soft', 'subtle'],
  ...Object.fromEntries(FIELD_COMPONENTS.map(component => [component, ['outline', 'soft', 'subtle', 'ghost', 'none']]))
}

const VARIANT_GROUPS: Record<VariantGroup, string[]> = {
  buttons: ['button', 'badge'],
  panels: ['card', 'alert', 'empty'],
  inputs: FIELD_COMPONENTS
}

const COLOR_SUPPORT = ['button', 'badge', ...FIELD_COMPONENTS]

const SIZE_SUPPORT = [
  'button',
  'badge',
  ...FIELD_COMPONENTS,
  'inputRating',
  'tabs',
  'checkbox',
  'checkboxGroup',
  'radioGroup',
  'switch',
  'slider',
  'stepper',
  'calendar',
  'colorPicker',
  'fileUpload',
  'formField',
  'fieldGroup',
  'dropdownMenu',
  'contextMenu',
  'commandPalette',
  'listbox'
]

function nearestShade(value: number): Shade {
  return SHADES.reduce((best, stop) => (Math.abs(stop - value) < Math.abs(best - value) ? stop : best))
}

function shadeRef(ramp: ColorAlias, stop: ShadeStop | number): string {
  if (stop === 'white' || stop === 'black') {
    return stop
  }
  return `var(--ui-color-${ramp}-${nearestShade(stop)})`
}

export function styleTokenShades(style: StyleOptions | undefined): {
  light: Record<string, string>
  dark: Record<string, string>
} {
  const light: Record<string, string> = {}
  const dark: Record<string, string> = {}

  for (const [token, shade] of Object.entries(style?.tokenShades ?? {})) {
    const target = TOKEN_SHADE_TARGETS.find(target => target.token === token)
    if (!target) {
      continue
    }
    if (shade.light !== undefined) {
      light[token] = shadeRef(target.ramp, shade.light)
    }
    if (shade.dark !== undefined) {
      dark[token] = shadeRef(target.ramp, shade.dark)
    }
  }

  return { light, dark }
}

export function styleComponents(style: StyleOptions | undefined): Record<string, Record<string, unknown>> {
  const defaults: Record<string, Record<string, unknown>> = {}
  const styleDefaults = style?.defaults

  const variant = styleDefaults?.variant
  if (variant && variant !== 'default') {
    for (const [component, supported] of Object.entries(VARIANT_SUPPORT)) {
      if (supported.includes(variant)) {
        defaults[component] = { defaultVariants: { variant } }
      }
    }
  }

  for (const [group, components] of Object.entries(VARIANT_GROUPS)) {
    const groupVariant = styleDefaults?.variants?.[group as VariantGroup]
    if (groupVariant && groupVariant !== 'default') {
      for (const component of components) {
        if (VARIANT_SUPPORT[component]?.includes(groupVariant)) {
          const previous = defaults[component] as { defaultVariants?: Record<string, string> } | undefined
          defaults[component] = {
            ...defaults[component],
            defaultVariants: { ...previous?.defaultVariants, variant: groupVariant }
          }
        }
      }
    }
  }

  for (const [group, components] of Object.entries(VARIANT_GROUPS)) {
    const groupColor = styleDefaults?.colors?.[group as VariantGroup]
    if (groupColor && groupColor !== 'default') {
      for (const component of components) {
        if (COLOR_SUPPORT.includes(component)) {
          const previous = defaults[component] as { defaultVariants?: Record<string, string> } | undefined
          defaults[component] = {
            ...defaults[component],
            defaultVariants: { ...previous?.defaultVariants, color: groupColor }
          }
        }
      }
    }
  }

  const size = styleDefaults?.size
  if (size && size !== 'default') {
    for (const component of SIZE_SUPPORT) {
      const previous = defaults[component] as { defaultVariants?: Record<string, string> } | undefined
      defaults[component] = {
        ...defaults[component],
        defaultVariants: { ...previous?.defaultVariants, size }
      }
    }
  }

  return defaults
}

type Mergeable = string | number | boolean | null | undefined | ((...args: unknown[]) => unknown) | Mergeable[] | { [key: string]: Mergeable }

function mergeValues(base: Mergeable, extra: Mergeable): Mergeable {
  if (extra === undefined) {
    return base
  }
  if (base === undefined) {
    return extra
  }
  if (typeof base === 'function') {
    if (typeof extra === 'function') {
      return (...args: unknown[]) => {
        const baseResult = base(...args)
        const extraResult = extra(...args)
        if (Array.isArray(baseResult) || Array.isArray(extraResult)) {
          return [baseResult, extraResult].flat()
        }
        return [baseResult, extraResult]
      }
    }
    return (...args: unknown[]) => {
      const baseResult = base(...args)
      if (Array.isArray(baseResult)) {
        return [...baseResult, extra]
      }
      return [baseResult, extra]
    }
  }
  if (typeof extra === 'function') {
    return (...args: unknown[]) => {
      const extraResult = extra(...args)
      if (Array.isArray(extraResult)) {
        return [base, ...extraResult]
      }
      return [base, extraResult]
    }
  }
  if (Array.isArray(base) && Array.isArray(extra)) {
    return [...base, ...extra]
  }
  if (typeof base === 'string' && typeof extra === 'string') {
    return `${base} ${extra}`.trim()
  }
  if (isPlainObject(base) && isPlainObject(extra)) {
    const result: Record<string, Mergeable> = { ...base }
    for (const key of Object.keys(extra)) {
      result[key] = mergeValues(base[key], extra[key])
    }
    return result
  }
  return extra
}

function isPlainObject(value: unknown): value is Record<string, Mergeable> {
  return typeof value === 'object' && value !== null && !Array.isArray(value) && !(value instanceof Function)
}

export function mergeUi(
  base: Record<string, unknown> | undefined,
  extra: Record<string, unknown> | undefined
): Record<string, Record<string, unknown>> {
  const result: Record<string, Record<string, unknown>> = {}
  const keys = new Set([...Object.keys(base ?? {}), ...Object.keys(extra ?? {})])
  for (const key of keys) {
    const merged = mergeValues(base?.[key] as Mergeable, extra?.[key] as Mergeable)
    if (isPlainObject(merged) && Object.keys(merged).length) {
      result[key] = merged as Record<string, unknown>
    }
  }
  return result
}

export function allTouchedComponents(presets: readonly ThemePreset[]): string[] {
  const keys = new Set<string>([
    ...Object.keys(VARIANT_SUPPORT),
    ...SIZE_SUPPORT,
    ...COLOR_SUPPORT
  ])
  for (const preset of presets) {
    for (const key of Object.keys(preset.doc.components ?? {})) {
      keys.add(key)
    }
  }
  return [...keys]
}

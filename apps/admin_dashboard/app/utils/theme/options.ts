import type { Shade, ThemePresetDoc } from './types'
import { BASE_COLORS } from './types'
import { presets } from './presets'

export const CUSTOM_PRESET_ID = 'custom'
export const BLACK_PRIMARY = 'black'
export const DEFAULT_FONT_FAMILY = 'Public Sans'
export const DEFAULT_RADIUS = 'default' as const

export type ThemeRadiusValue = typeof DEFAULT_RADIUS | number

export interface ThemeCustomization {
  primary: string
  neutral: string
  fontFamily: string
  radius: ThemeRadiusValue
}

export const PRIMARY_PALETTES = [
  'red',
  'orange',
  'amber',
  'yellow',
  'lime',
  'green',
  'emerald',
  'teal',
  'cyan',
  'sky',
  'blue',
  'indigo',
  'violet',
  'purple',
  'fuchsia',
  'pink',
  'rose',
  'cobalt',
  'carbon',
  'clay',
  BLACK_PRIMARY
] as const

export const NEUTRAL_PALETTES = [
  'slate',
  'gray',
  'zinc',
  'neutral',
  'stone',
  'taupe',
  'mauve',
  'mist',
  'olive',
  'cobalt-gray',
  'carbon',
  'saturated-mauve',
  'parchment'
] as const

export const FONT_FAMILIES = [
  DEFAULT_FONT_FAMILY,
  'Geist',
  'Roboto',
  'Figtree',
  'Nunito',
  'Manrope',
  'Inter',
  'Plus Jakarta Sans',
  'Bricolage Grotesque',
  'Outfit',
  'Poppins',
  'DM Sans'
] as const

export const RADIUS_VALUES = [0, 0.125, 0.375, 0.5, 0.625, 0.75] as const

const paletteDefinitions = new Map<string, NonNullable<ThemePresetDoc['palettes']>[string]>()
for (const preset of presets) {
  for (const [name, palette] of Object.entries(preset.doc.palettes ?? {})) {
    if (!paletteDefinitions.has(name)) {
      paletteDefinitions.set(name, palette)
    }
  }
}

export function paletteDefinition(name: string) {
  return paletteDefinitions.get(name)
}

export function paletteSwatchColor(palette: string, shade: number = 500): string {
  if (palette === BLACK_PRIMARY) {
    return shade === 400 ? 'white' : 'black'
  }
  const customShade = paletteDefinition(palette)?.shades?.[shade as Shade]
  if (customShade) {
    return customShade
  }
  return `var(--color-${palette}-${shade})`
}

export function customizationFromDoc(doc: ThemePresetDoc): ThemeCustomization {
  return {
    primary: doc.blackAsPrimary ? BLACK_PRIMARY : (doc.colors?.primary ?? BASE_COLORS.primary),
    neutral: doc.colors?.neutral ?? BASE_COLORS.neutral,
    fontFamily: doc.font?.sans ?? DEFAULT_FONT_FAMILY,
    radius: doc.radius ?? DEFAULT_RADIUS
  }
}

export function buildCustomDoc(baseDoc: ThemePresetDoc, customization: ThemeCustomization): ThemePresetDoc {
  const doc = structuredClone(baseDoc)
  const colors = { ...doc.colors }

  if (customization.primary === BLACK_PRIMARY) {
    doc.blackAsPrimary = true
    delete colors.primary
  } else {
    delete doc.blackAsPrimary
    colors.primary = customization.primary
  }
  colors.neutral = customization.neutral
  doc.colors = colors

  const palettes = { ...doc.palettes }
  for (const name of [customization.primary, customization.neutral]) {
    const definition = paletteDefinition(name)
    if (definition && !palettes[name]) {
      palettes[name] = structuredClone(definition)
    }
  }
  if (Object.keys(palettes).length) {
    doc.palettes = palettes
  } else {
    delete doc.palettes
  }

  doc.font = { ...doc.font, sans: customization.fontFamily }

  if (customization.radius === DEFAULT_RADIUS) {
    delete doc.radius
  } else {
    doc.radius = customization.radius
  }

  return doc
}

export function isValidCustomization(value: unknown): value is ThemeCustomization {
  if (typeof value !== 'object' || value === null) {
    return false
  }
  const candidate = value as Partial<ThemeCustomization>
  return (
    (PRIMARY_PALETTES as readonly string[]).includes(candidate.primary ?? '')
    && (NEUTRAL_PALETTES as readonly string[]).includes(candidate.neutral ?? '')
    && (FONT_FAMILIES as readonly string[]).includes(candidate.fontFamily ?? '')
    && (
      candidate.radius === DEFAULT_RADIUS
      || (typeof candidate.radius === 'number' && (RADIUS_VALUES as readonly number[]).includes(candidate.radius))
    )
  )
}

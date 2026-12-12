import { randomInt } from './index'

export const HEX_COLOR_PATTERN = /^#?[0-9a-fA-F]{6}$/

const HEX_PREFIX = /^#/
const DEFAULT_SUGGESTED_COLOR_COUNT = 10
const MAX_GENERATION_ATTEMPTS = 50
const HUE_MAX = 359
const SATURATION_MIN = 55
const SATURATION_MAX = 85
const LIGHTNESS_MIN = 40
const LIGHTNESS_MAX = 60

export function normalizeHexColor(value: string): string | undefined {
  const trimmed = value.trim()
  if (!HEX_COLOR_PATTERN.test(trimmed)) {
    return undefined
  }
  return `#${trimmed.replace(HEX_PREFIX, '')}`.toUpperCase()
}

function hslToHex(hue: number, saturation: number, lightness: number): string {
  const a = saturation * Math.min(lightness, 1 - lightness)
  const channel = (n: number) => {
    const k = (n + hue / 30) % 12
    const value = lightness - a * Math.max(-1, Math.min(k - 3, 9 - k, 1))
    return Math.round(255 * value)
      .toString(16)
      .padStart(2, '0')
  }
  return `#${channel(0)}${channel(8)}${channel(4)}`.toUpperCase()
}

export function generateSuggestedColors(
  count: number = DEFAULT_SUGGESTED_COLOR_COUNT
): string[] {
  const colors = new Set<string>()
  let attempts = 0

  while (colors.size < count && attempts < MAX_GENERATION_ATTEMPTS) {
    attempts += 1
    colors.add(hslToHex(
      randomInt(0, HUE_MAX),
      randomInt(SATURATION_MIN, SATURATION_MAX) / 100,
      randomInt(LIGHTNESS_MIN, LIGHTNESS_MAX) / 100
    ))
  }

  return [...colors]
}

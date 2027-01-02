import {
  CalendarDate,
  type DateValue
} from '@internationalized/date'
import type { CatechistPersonalInfo } from '~/types/catechist-profile'

/**
 * Keep these rules in sync with
 * `libs/domain/src/domain/directory/constants.py`.
 */
export const CATECHIST_CODE_PREFIX = 'GLV-'
export const CATECHIST_CODE_MAX_LENGTH = 20
export const CATECHIST_CODE_SUFFIX_PATTERN = /^[A-Z0-9]+$/

export interface CatechistDisplayFields {
  title_name?: string | null
  saint_name?: string | null
  full_name?: string | null
  code?: string | null
}

const DATE_LOCALE = 'vi-VN'
const DATE_TIME_ZONE = 'Asia/Ho_Chi_Minh'

const dateFormatter = new Intl.DateTimeFormat(DATE_LOCALE, {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  timeZone: DATE_TIME_ZONE
})

const ISO_DATE_PATTERN = /^(\d{4})-(\d{2})-(\d{2})$/
const MONTH_DAY_KEY_PATTERN = /^(\d{2})-(\d{2})$/
const DAY_MONTH_INPUT_PATTERN = /^(\d{1,2})\/(\d{1,2})$/

export function catechistCodeSuffixMaxLength(): number {
  return Math.max(0, CATECHIST_CODE_MAX_LENGTH - CATECHIST_CODE_PREFIX.length)
}

export function composeCatechistCode(suffix: string): string {
  return `${CATECHIST_CODE_PREFIX}${suffix}`
}

export function catechistLabel(catechist: CatechistDisplayFields): string {
  const fullName = catechist.full_name ?? ''
  const parts = [
    catechist.title_name,
    catechist.saint_name,
    fullName
  ].filter((part): part is string => Boolean(part?.trim()))
  const label = parts.join(' ')
  return catechist.code ? `${label} (${catechist.code})` : label
}

export function catechistFullName(
  personal: Pick<CatechistPersonalInfo, 'lastName' | 'middleName' | 'firstName'>
): string {
  return [
    personal.lastName,
    personal.middleName,
    personal.firstName
  ]
    .map(part => part.trim())
    .filter(Boolean)
    .join(' ')
}

export function catechistInitials(fullName: string): string {
  const words = fullName.trim().split(/\s+/).filter(Boolean)
  if (words.length === 0) {
    return ''
  }
  if (words.length === 1) {
    return words[0]!.slice(0, 2).toUpperCase()
  }
  return words
    .slice(-2)
    .map(word => word.charAt(0))
    .join('')
    .toUpperCase()
}

export function formatCatechistDate(value: string): string {
  const trimmed = value.trim()
  if (!trimmed) {
    return ''
  }
  const date = new Date(trimmed)
  if (Number.isNaN(date.getTime())) {
    return ''
  }
  return dateFormatter.format(date)
}

export function formatCatechistDayMonth(value: string): string {
  const trimmed = value.trim()
  if (!trimmed) {
    return ''
  }
  const isoMatch = ISO_DATE_PATTERN.exec(trimmed)
  if (isoMatch) {
    return `${isoMatch[3]}/${isoMatch[2]}`
  }
  const keyMatch = MONTH_DAY_KEY_PATTERN.exec(trimmed)
  if (keyMatch) {
    return `${keyMatch[2]}/${keyMatch[1]}`
  }
  return ''
}

export function isValidCatechistDayMonth(value: string): boolean {
  const match = DAY_MONTH_INPUT_PATTERN.exec(value.trim())
  if (!match) {
    return false
  }
  const day = Number(match[1])
  const month = Number(match[2])
  if (month < 1 || month > 12 || day < 1) {
    return false
  }
  const date = new Date(Date.UTC(2000, month - 1, day))
  return date.getUTCMonth() === month - 1 && date.getUTCDate() === day
}

export function catechistDayMonthKey(value: string): string {
  const match = DAY_MONTH_INPUT_PATTERN.exec(value.trim())
  if (!match) {
    return ''
  }
  return `${match[2]!.padStart(2, '0')}-${match[1]!.padStart(2, '0')}`
}

export function catechistPatronSaintDayKey(
  day: number | null | undefined,
  month: number | null | undefined
): string {
  if (day === null || day === undefined || month === null || month === undefined) {
    return ''
  }
  return `${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`
}

export function catechistPatronSaintDayParts(value: string): {
  day: number | null
  month: number | null
} {
  const match = MONTH_DAY_KEY_PATTERN.exec(value.trim())
  if (!match) {
    return { day: null, month: null }
  }
  return {
    day: Number(match[2]),
    month: Number(match[1])
  }
}

export function parseCatechistDate(value: string): CalendarDate | undefined {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value.trim())
  if (!match) {
    return undefined
  }
  try {
    return new CalendarDate(
      Number(match[1]),
      Number(match[2]),
      Number(match[3])
    )
  } catch {
    return undefined
  }
}

export function catechistDateKey(value: DateValue | undefined): string {
  if (!value) {
    return ''
  }
  return [
    String(value.year).padStart(4, '0'),
    String(value.month).padStart(2, '0'),
    String(value.day).padStart(2, '0')
  ].join('-')
}

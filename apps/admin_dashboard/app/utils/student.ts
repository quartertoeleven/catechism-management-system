import {
  CalendarDate,
  type DateValue
} from '@internationalized/date'
import type {
  UpdateStudentProfileRequest,
  StudentProfileResponse
} from '~/generated-client'
import type {
  ParentGuardianLink,
  StudentPersonalInfo,
  StudentProfile
} from '~/types/student-profile'
import {
  contactEntryToPayload,
  mapContactEntry
} from '~/utils/student-contact-form'
import { parentGuardianFromResponse } from '~/utils/parent-guardian'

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

export function studentFullName(
  personal: Pick<StudentPersonalInfo, 'lastName' | 'middleName' | 'firstName'>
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

export function studentInitials(fullName: string): string {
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

export function formatStudentDate(value: string): string {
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

export function formatStudentDayMonth(value: string): string {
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

export function isValidStudentDayMonth(value: string): boolean {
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

export function studentDayMonthKey(value: string): string {
  const match = DAY_MONTH_INPUT_PATTERN.exec(value.trim())
  if (!match) {
    return ''
  }
  return `${match[2]!.padStart(2, '0')}-${match[1]!.padStart(2, '0')}`
}

export function studentPatronSaintDayKey(
  day: number | null | undefined,
  month: number | null | undefined
): string {
  if (day === null || day === undefined || month === null || month === undefined) {
    return ''
  }
  return `${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`
}

export function studentPatronSaintDayParts(value: string): {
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

export function parseStudentDate(value: string): CalendarDate | undefined {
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

export function studentDateKey(value: DateValue | undefined): string {
  if (!value) {
    return ''
  }
  return [
    String(value.year).padStart(4, '0'),
    String(value.month).padStart(2, '0'),
    String(value.day).padStart(2, '0')
  ].join('-')
}

export function studentProfileFromResponse(
  value: StudentProfileResponse
): StudentProfile {
  const parentGuardians: ParentGuardianLink[] = value.parent_guardians.map(link => ({
    id: link.id,
    relation: {
      id: link.relation.id,
      code: link.relation.code,
      name: link.relation.name
    },
    parentGuardian: parentGuardianFromResponse(link.parent_guardian)
  }))

  return {
    id: value.id,
    code: value.code,
    isActive: value.is_active,
    personal: {
      saintName: value.personal.saint_name ?? '',
      lastName: value.personal.last_name,
      middleName: value.personal.middle_name ?? '',
      firstName: value.personal.first_name,
      gender: value.personal.gender,
      dateOfBirth: value.personal.date_of_birth ?? '',
      patronSaintDay: studentPatronSaintDayKey(
        value.personal.patron_saint_day,
        value.personal.patron_saint_month
      )
    },
    parish: {
      parish: value.parish.parish ?? '',
      parishZone: value.parish.parish_zone ?? '',
      parishSubZone: value.parish.parish_sub_zone ?? ''
    },
    contact: {
      address1: value.contact.address1 ?? '',
      address2: value.contact.address2 ?? '',
      contacts: value.contact.contacts.map(mapContactEntry)
    },
    parentGuardians
  }
}

export function studentUpdateRequestFromProfile(
  value: StudentProfile
): UpdateStudentProfileRequest {
  const { day, month } = studentPatronSaintDayParts(
    value.personal.patronSaintDay
  )

  return {
    personal: {
      saint_name: value.personal.saintName.trim() || null,
      last_name: value.personal.lastName.trim(),
      middle_name: value.personal.middleName.trim() || null,
      first_name: value.personal.firstName.trim(),
      gender: value.personal.gender,
      date_of_birth: value.personal.dateOfBirth.trim() || null,
      patron_saint_day: day,
      patron_saint_month: month
    },
    parish: {
      parish: value.parish.parish.trim() || null,
      parish_zone: value.parish.parishZone.trim() || null,
      parish_sub_zone: value.parish.parishSubZone.trim() || null
    },
    contact: {
      address1: value.contact.address1.trim() || null,
      address2: value.contact.address2.trim() || null,
      contacts: value.contact.contacts.map(contactEntryToPayload)
    }
  }
}

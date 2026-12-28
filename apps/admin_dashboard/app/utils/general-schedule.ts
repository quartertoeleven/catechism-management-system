export const SCHEDULE_TIME_ZONE = 'Asia/Ho_Chi_Minh'
const LOCALE = 'vi-VN'

export const GENERAL_SCHEDULE_NAME_MAX_LENGTH = 100
export const GRADE_SCHEDULE_NAME_MAX_LENGTH = 100

const dateFormatter = new Intl.DateTimeFormat(LOCALE, {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  timeZone: SCHEDULE_TIME_ZONE
})

const weekdayFormatter = new Intl.DateTimeFormat(LOCALE, {
  weekday: 'long',
  timeZone: SCHEDULE_TIME_ZONE
})

const timeFormatter = new Intl.DateTimeFormat(LOCALE, {
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
  timeZone: SCHEDULE_TIME_ZONE
})

const dateKeyFormatter = new Intl.DateTimeFormat('en-CA', {
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  timeZone: SCHEDULE_TIME_ZONE
})

export function formatScheduleDate(value: string): string {
  return dateFormatter.format(new Date(value))
}

export function formatScheduleWeekday(value: string): string {
  return weekdayFormatter.format(new Date(value))
}

export function scheduleWeekdayIndex(value: string): number {
  const [year, month, day] = scheduleDateKey(value).split('-')
  return new Date(
    Date.UTC(Number(year), Number(month) - 1, Number(day))
  ).getUTCDay()
}

export function scheduleDateKey(value: string): string {
  const parts = dateKeyFormatter.formatToParts(new Date(value))
  const part = (type: Intl.DateTimeFormatPartTypes) =>
    parts.find(item => item.type === type)?.value ?? ''
  return `${part('year')}-${part('month')}-${part('day')}`
}

export function formatScheduleTime(value: string): string {
  return timeFormatter.format(new Date(value))
}

export function formatScheduleTimeRange(
  startAt: string,
  endAt: string | null
): string {
  const start = formatScheduleTime(startAt)
  if (endAt === null) {
    return start
  }
  if (scheduleDateKey(startAt) === scheduleDateKey(endAt)) {
    return `${start} - ${formatScheduleTime(endAt)}`
  }
  return `${formatScheduleDate(startAt)} ${start} - ${formatScheduleDate(endAt)} ${formatScheduleTime(endAt)}`
}

export function scheduleColorValue(
  color: string | null | undefined
): string | undefined {
  if (!color) {
    return undefined
  }
  return color.startsWith('#') ? color : `#${color}`
}

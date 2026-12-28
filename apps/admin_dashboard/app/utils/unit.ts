/**
 * Keep these rules in sync with
 * `libs/domain/src/domain/study_year/constants.py`.
 */
export const UNIT_CODE_MAX_LENGTH = 50
export const UNIT_NAME_MAX_LENGTH = 50
export const UNIT_CODE_PATTERN = /^[A-Z0-9_]+$/
export const UNIT_CODE_SEPARATOR = '-'

export function unitCodeSuffixMaxLength(gradeCode: string): number {
  return Math.max(
    0,
    UNIT_CODE_MAX_LENGTH - gradeCode.length - UNIT_CODE_SEPARATOR.length
  )
}

export function composeUnitCode(gradeCode: string, suffix: string): string {
  return `${gradeCode}${UNIT_CODE_SEPARATOR}${suffix}`
}

export function unitCodeSuffix(fullCode: string, gradeCode: string): string {
  const prefix = `${gradeCode}${UNIT_CODE_SEPARATOR}`
  return fullCode.startsWith(prefix) ? fullCode.slice(prefix.length) : fullCode
}

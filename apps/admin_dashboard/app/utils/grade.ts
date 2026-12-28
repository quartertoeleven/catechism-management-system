/**
 * Keep these rules in sync with
 * `libs/domain/src/domain/study_year/constants.py`.
 */
export const GRADE_CODE_MAX_LENGTH = 20
export const GRADE_NAME_MAX_LENGTH = 50
export const GRADE_CODE_PATTERN = /^[A-Z0-9_]+$/
export const GRADE_CODE_SEPARATOR = '-'

export const SELECTED_GRADE_CODE_KEY = 'cms.selected-grade-code'

export function composeGradeCode(studyYearCode: string, suffix: string): string {
  return `${studyYearCode}${GRADE_CODE_SEPARATOR}${suffix}`
}

export function gradeCodeSuffixMaxLength(studyYearCode: string): number {
  return Math.max(
    0,
    GRADE_CODE_MAX_LENGTH - studyYearCode.length - GRADE_CODE_SEPARATOR.length
  )
}

export function gradeCodeSuffix(fullCode: string, studyYearCode: string): string {
  const prefix = `${studyYearCode}${GRADE_CODE_SEPARATOR}`
  return fullCode.startsWith(prefix) ? fullCode.slice(prefix.length) : fullCode
}

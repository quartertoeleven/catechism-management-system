import * as z from 'zod'
import type { DateValue } from '@internationalized/date'
import { STUDENT_GENDER_CODES } from '~/types/student-profile'
import {
  STUDENT_FULL_NAME_MAX_LENGTH,
  STUDENT_FULL_NAME_MIN_WORDS,
  STUDENT_NAME_MAX_LENGTH
} from '~/utils/student-constants'

type Translate = (key: string, named?: Record<string, unknown>) => string

export function createStudentCreateSchema(t: Translate) {
  return z.object({
    saintName: z.string()
      .trim()
      .max(
        STUDENT_NAME_MAX_LENGTH,
        t('dictionary.students.profile.personal.validation.saintNameMax', {
          max: STUDENT_NAME_MAX_LENGTH
        })
      ),
    fullName: z.string()
      .trim()
      .min(1, t('dictionary.students.createDialog.validation.fullNameRequired'))
      .max(
        STUDENT_FULL_NAME_MAX_LENGTH,
        t('dictionary.students.createDialog.validation.fullNameMax', {
          max: STUDENT_FULL_NAME_MAX_LENGTH
        })
      )
      .superRefine((value, ctx) => {
        const parts = value.split(/\s+/).filter(Boolean)
        if (parts.length < STUDENT_FULL_NAME_MIN_WORDS) {
          ctx.addIssue({
            code: 'custom',
            message: t(
              'dictionary.students.createDialog.validation.fullNameMinWords'
            )
          })
          return
        }
        const lastName = parts[0]!
        const firstName = parts[parts.length - 1]!
        const middleName = parts.slice(1, -1).join(' ')
        if (
          [lastName, middleName, firstName].some(
            part => part.length > STUDENT_NAME_MAX_LENGTH
          )
        ) {
          ctx.addIssue({
            code: 'custom',
            message: t(
              'dictionary.students.createDialog.validation.fullNamePartMax',
              { max: STUDENT_NAME_MAX_LENGTH }
            )
          })
        }
      }),
    gender: z.enum(STUDENT_GENDER_CODES, {
      message: t('dictionary.students.profile.personal.validation.genderRequired')
    }),
    dateOfBirth: z.custom<DateValue | undefined>(() => true)
  })
}

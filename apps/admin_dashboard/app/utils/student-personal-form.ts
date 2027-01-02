import * as z from 'zod'
import type { DateValue } from '@internationalized/date'
import { STUDENT_GENDER_CODES } from '~/types/student-profile'
import { STUDENT_NAME_MAX_LENGTH } from '~/utils/student-constants'
import { isValidStudentDayMonth } from '~/utils/student'

type Translate = (key: string, named?: Record<string, unknown>) => string

export function createStudentPersonalSchema(t: Translate) {
  return z.object({
    saintName: z.string()
      .trim()
      .max(
        STUDENT_NAME_MAX_LENGTH,
        t('dictionary.students.profile.personal.validation.saintNameMax', {
          max: STUDENT_NAME_MAX_LENGTH
        })
      ),
    lastName: z.string()
      .trim()
      .min(1, t('dictionary.students.profile.personal.validation.lastNameRequired'))
      .max(
        STUDENT_NAME_MAX_LENGTH,
        t('dictionary.students.profile.personal.validation.lastNameMax', {
          max: STUDENT_NAME_MAX_LENGTH
        })
      ),
    middleName: z.string()
      .trim()
      .max(
        STUDENT_NAME_MAX_LENGTH,
        t('dictionary.students.profile.personal.validation.middleNameMax', {
          max: STUDENT_NAME_MAX_LENGTH
        })
      ),
    firstName: z.string()
      .trim()
      .min(1, t('dictionary.students.profile.personal.validation.firstNameRequired'))
      .max(
        STUDENT_NAME_MAX_LENGTH,
        t('dictionary.students.profile.personal.validation.firstNameMax', {
          max: STUDENT_NAME_MAX_LENGTH
        })
      ),
    gender: z.enum(STUDENT_GENDER_CODES, {
      message: t('dictionary.students.profile.personal.validation.genderRequired')
    }),
    dateOfBirth: z.custom<DateValue | undefined>(() => true),
    patronSaintDay: z.string()
      .trim()
      .refine(
        value => value === '' || isValidStudentDayMonth(value),
        {
          message: t(
            'dictionary.students.profile.personal.validation.patronSaintDayInvalid'
          )
        }
      )
  })
}

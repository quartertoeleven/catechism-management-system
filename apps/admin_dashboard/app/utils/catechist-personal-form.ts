import * as z from 'zod'
import type { DateValue } from '@internationalized/date'
import {
  CATECHIST_GENDER_CODES,
  CATECHIST_TITLE_CODES
} from '~/types/catechist-profile'
import { isValidCatechistDayMonth } from '~/utils/catechist'

type Translate = (key: string) => string

export function createCatechistPersonalSchema(t: Translate) {
  return z.object({
    titleCode: z.enum(CATECHIST_TITLE_CODES, {
      message: t('dictionary.catechists.profile.personal.validation.titleRequired')
    }),
    saintName: z.string().trim(),
    lastName: z.string()
      .trim()
      .min(1, t('dictionary.catechists.profile.personal.validation.lastNameRequired')),
    middleName: z.string().trim(),
    firstName: z.string()
      .trim()
      .min(1, t('dictionary.catechists.profile.personal.validation.firstNameRequired')),
    gender: z.enum(CATECHIST_GENDER_CODES, {
      message: t('dictionary.catechists.profile.personal.validation.genderRequired')
    }),
    dateOfBirth: z.custom<DateValue | undefined>(() => true),
    patronSaintDay: z.string()
      .trim()
      .refine(
        value => value === '' || isValidCatechistDayMonth(value),
        {
          message: t(
            'dictionary.catechists.profile.personal.validation.patronSaintDayInvalid'
          )
        }
      )
  })
}

import * as z from 'zod'
import type { ParentGuardianResponse } from '~/generated-client'
import type {
  ParentGuardianProfile,
  StudentContactTypeOption
} from '~/types/student-profile'
import {
  createStudentContactsSchema,
  mapContactEntry
} from '~/utils/student-contact-form'
import {
  STUDENT_JOB_MAX_LENGTH,
  STUDENT_NAME_MAX_LENGTH
} from '~/utils/student-constants'

type Translate = (key: string, named?: Record<string, unknown>) => string

export function parentGuardianLabel(
  guardian: Pick<ParentGuardianProfile, 'fullName' | 'saintName'>
): string {
  const saintName = guardian.saintName.trim()
  const fullName = guardian.fullName.trim()
  return [saintName, fullName].filter(Boolean).join(' ')
}

export function parentGuardianFromResponse(
  value: ParentGuardianResponse
): ParentGuardianProfile {
  return {
    id: value.id,
    fullName: value.full_name,
    saintName: value.saint_name ?? '',
    job: value.job ?? '',
    note: value.note ?? '',
    contacts: value.contacts.map(mapContactEntry)
  }
}

export function createParentGuardianSchema(
  t: Translate,
  getContactTypes: () => StudentContactTypeOption[]
) {
  return z.object({
    fullName: z.string()
      .trim()
      .min(1, t('dictionary.parentGuardians.form.validation.fullNameRequired'))
      .max(
        STUDENT_NAME_MAX_LENGTH,
        t('dictionary.parentGuardians.form.validation.fullNameMax', {
          max: STUDENT_NAME_MAX_LENGTH
        })
      ),
    saintName: z.string()
      .trim()
      .max(
        STUDENT_NAME_MAX_LENGTH,
        t('dictionary.parentGuardians.form.validation.saintNameMax', {
          max: STUDENT_NAME_MAX_LENGTH
        })
      ),
    job: z.string()
      .trim()
      .max(
        STUDENT_JOB_MAX_LENGTH,
        t('dictionary.parentGuardians.form.validation.jobMax', {
          max: STUDENT_JOB_MAX_LENGTH
        })
      ),
    note: z.string(),
    contacts: createStudentContactsSchema(t, getContactTypes)
  })
}

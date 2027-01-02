import * as z from 'zod'
import type { ContactUpdateFields } from '~/generated-client'
import type {
  StudentContactEntry,
  StudentContactTypeOption
} from '~/types/student-profile'

type Translate = (key: string, named?: Record<string, unknown>) => string

interface ContactResponseLike {
  id: string
  contact_type: {
    id: string
  }
  value: string
  is_primary: boolean
  note?: string | null
}

export function mapContactEntry(
  contact: ContactResponseLike
): StudentContactEntry {
  return {
    key: contact.id,
    id: contact.id,
    contactTypeId: contact.contact_type.id,
    value: contact.value,
    isPrimary: contact.is_primary,
    note: contact.note ?? ''
  }
}

export function contactEntryToPayload(
  contact: StudentContactEntry
): ContactUpdateFields {
  return {
    id: contact.id,
    contact_type_id: contact.contactTypeId,
    value: contact.value.trim(),
    is_primary: contact.isPrimary,
    note: contact.note.trim() || null
  }
}

export function createStudentContactsSchema(
  t: Translate,
  getContactTypes: () => StudentContactTypeOption[]
) {
  return z.array(z.object({
    key: z.string(),
    id: z.string().nullable(),
    contactTypeId: z.string()
      .min(1, t('dictionary.students.profile.contact.validation.contactTypeRequired')),
    value: z.string()
      .trim()
      .min(1, t('dictionary.students.profile.contact.validation.contactValueRequired')),
    isPrimary: z.boolean(),
    note: z.string()
  })).superRefine((contacts, context) => {
    const contactTypes = new Map(
      getContactTypes().map(contactType => [contactType.id, contactType])
    )

    contacts.forEach((contact, index) => {
      const contactType = contactTypes.get(contact.contactTypeId)
      if (contactType?.code !== 'EMAIL' || !contact.value) {
        return
      }
      if (!z.email().safeParse(contact.value).success) {
        context.addIssue({
          code: 'custom',
          path: [index, 'value'],
          message: t('dictionary.students.profile.contact.validation.emailInvalid')
        })
      }
    })
  })
}

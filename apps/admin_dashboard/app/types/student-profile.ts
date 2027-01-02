import type { DateValue } from '@internationalized/date'

export const STUDENT_GENDER_CODES = ['MALE', 'FEMALE'] as const
export type StudentGender = typeof STUDENT_GENDER_CODES[number]

export interface StudentContactTypeOption {
  id: string
  code: string
  name: string
  iconName: string | null
  isActive: boolean
}

export interface StudentContactEntry {
  key: string
  id: string | null
  contactTypeId: string
  value: string
  isPrimary: boolean
  note: string
}

export interface StudentPersonalInfo {
  saintName: string
  lastName: string
  middleName: string
  firstName: string
  gender: StudentGender
  dateOfBirth: string
  patronSaintDay: string
}

export interface StudentPersonalFormState {
  saintName: string
  lastName: string
  middleName: string
  firstName: string
  gender: StudentGender | undefined
  dateOfBirth: DateValue | undefined
  patronSaintDay: string
}

export interface StudentCreateFormState {
  saintName: string
  fullName: string
  gender: StudentGender | undefined
  dateOfBirth: DateValue | undefined
}

export interface StudentParishInfo {
  parish: string
  parishZone: string
  parishSubZone: string
}

export interface StudentContactInfo {
  address1: string
  address2: string
  contacts: StudentContactEntry[]
}

export interface ParentGuardianProfile {
  id: string
  fullName: string
  saintName: string
  job: string
  note: string
  contacts: StudentContactEntry[]
}

export interface ParentGuardianFormState {
  fullName: string
  saintName: string
  job: string
  note: string
  contacts: StudentContactEntry[]
}

export interface ParentGuardianRelation {
  id: string
  code: string
  name: string
}

export interface ParentGuardianLink {
  id: string
  relation: ParentGuardianRelation
  parentGuardian: ParentGuardianProfile
}

export interface StudentProfile {
  id: string
  code: string
  isActive: boolean
  personal: StudentPersonalInfo
  parish: StudentParishInfo
  contact: StudentContactInfo
  parentGuardians: ParentGuardianLink[]
}

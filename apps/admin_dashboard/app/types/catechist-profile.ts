import type { DateValue } from '@internationalized/date'

export const CATECHIST_TITLE_CODES = ['CHA', 'SO', 'ANH', 'CHI'] as const
export type CatechistTitleCode = typeof CATECHIST_TITLE_CODES[number]

export const CATECHIST_GENDER_CODES = ['MALE', 'FEMALE'] as const
export type CatechistGender = typeof CATECHIST_GENDER_CODES[number]

export interface CatechistContactTypeOption {
  id: string
  code: string
  name: string
  iconName: string | null
  isActive: boolean
}

export interface CatechistContact {
  key: string
  id: string | null
  contactTypeId: string
  value: string
  isPrimary: boolean
}

export interface CatechistPersonalInfo {
  titleCode: CatechistTitleCode
  saintName: string
  lastName: string
  middleName: string
  firstName: string
  gender: CatechistGender
  dateOfBirth: string
  patronSaintDay: string
}

export interface CatechistPersonalFormState {
  titleCode: CatechistTitleCode | undefined
  saintName: string
  lastName: string
  middleName: string
  firstName: string
  gender: CatechistGender | undefined
  dateOfBirth: DateValue | undefined
  patronSaintDay: string
}

export interface CatechistContactInfo {
  address1: string
  address2: string
  contacts: CatechistContact[]
}

export interface CatechistSacramentInfo {
  baptismDate: string
  confirmationDate: string
  catechismGraduationDate: string
  catechistPromiseDate: string
}

export interface CatechistProfile {
  id: string
  code: string
  isActive: boolean
  hasAvatar: boolean
  personal: CatechistPersonalInfo
  contact: CatechistContactInfo
  sacraments: CatechistSacramentInfo
}

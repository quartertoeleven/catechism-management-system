import type { ComputedRef, InjectionKey, Ref } from 'vue'
import { inject, provide } from 'vue'
import type { StudentProfileResponse } from '~/generated-client'
import type {
  ParentGuardianProfile,
  ParentGuardianRelation,
  StudentContactTypeOption,
  StudentProfile
} from '~/types/student-profile'

export interface StudentProfileContext {
  studentCode: ComputedRef<string>
  profile: Ref<StudentProfile | null>
  contactTypes: ComputedRef<StudentContactTypeOption[]>
  relations: ComputedRef<ParentGuardianRelation[]>
  saveProfile: (
    nextProfile: StudentProfile,
    successKey: string
  ) => Promise<boolean>
  onProfileUpdated: (result: StudentProfileResponse) => void
  onGuardianUpdated: (guardian: ParentGuardianProfile) => void
}

const STUDENT_PROFILE_CONTEXT_KEY: InjectionKey<StudentProfileContext> = Symbol(
  'student-profile'
)

export function provideStudentProfileContext(
  context: StudentProfileContext
): void {
  provide(STUDENT_PROFILE_CONTEXT_KEY, context)
}

export function useStudentProfileContext(): StudentProfileContext {
  const context = inject(STUDENT_PROFILE_CONTEXT_KEY)
  if (!context) {
    throw new Error('Student profile context is not available')
  }
  return context
}

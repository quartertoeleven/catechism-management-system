import { createSharedComposable, useStorage } from '@vueuse/core'
import { SELECTED_GRADE_CODE_KEY } from '~/utils/grade'

const _useSelectedGrade = () => {
  const { selectionToken } = useSelectedStudyYear()
  const selectedGradeCode = useStorage<string | null>(
    SELECTED_GRADE_CODE_KEY,
    null
  )

  watch(selectionToken, () => {
    selectedGradeCode.value = null
  })

  function setSelectedGradeCode(code: string | null): void {
    selectedGradeCode.value = code
  }

  return {
    selectedGradeCode,
    setSelectedGradeCode
  }
}

export const useSelectedGrade = createSharedComposable(_useSelectedGrade)

import { createSharedComposable, useStorage } from '@vueuse/core'
import { SELECTED_STUDY_YEAR_CODE_KEY } from '~/utils/study-year'

const _useSelectedStudyYear = () => {
  const selectedCode = useStorage<string | null>(
    SELECTED_STUDY_YEAR_CODE_KEY,
    null
  )
  const isInitialized = ref(false)
  const selectionToken = ref(0)

  function setSelectedCode(code: string | null): void {
    selectedCode.value = code
  }

  function notifySelectionChanged(): void {
    selectionToken.value += 1
  }

  return {
    selectedCode,
    isInitialized,
    selectionToken,
    setSelectedCode,
    notifySelectionChanged
  }
}

export const useSelectedStudyYear = createSharedComposable(_useSelectedStudyYear)

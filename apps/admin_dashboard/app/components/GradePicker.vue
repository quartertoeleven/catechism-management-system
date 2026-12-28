<script setup lang="ts">
import {
  listGrades,
  type GradeResponse,
  type StudyYearResponse
} from '~/generated-client'

interface GradesData {
  studyYear: StudyYearResponse | null
  items: GradeResponse[]
}

const route = useRoute()
const { t } = useI18n()
const { selectedCode, isInitialized } = useSelectedStudyYear()
const { selectedGradeCode, setSelectedGradeCode } = useSelectedGrade()

const gradesData = ref<GradesData>({ studyYear: null, items: [] })
const gradesStatus = ref<'idle' | 'pending' | 'success' | 'error'>('idle')

let gradesRequestId = 0

const selectedGrade = computed(() => gradesData.value.items
  .find(grade => grade.code === selectedGradeCode.value) ?? null)

const gradeItems = computed(() => gradesData.value.items.map(grade => ({
  label: t('gradeSchedules.gradePicker.optionLabel', {
    name: grade.name,
    code: grade.code
  }),
  value: grade.code
})))

const routeGradeCode = computed(() => {
  const value = route.params.gradeId
  return typeof value === 'string' ? value : undefined
})

function syncSelectionFromRoute(): void {
  const gradeCode = routeGradeCode.value
  if (!gradeCode) {
    setSelectedGradeCode(null)
    return
  }

  if (gradesData.value.items.some(grade => grade.code === gradeCode)) {
    setSelectedGradeCode(gradeCode)
  } else {
    setSelectedGradeCode(null)
  }
}

async function loadGrades(): Promise<void> {
  const requestId = ++gradesRequestId

  if (!isInitialized.value || !selectedCode.value) {
    gradesData.value = { studyYear: null, items: [] }
    gradesStatus.value = 'idle'
    setSelectedGradeCode(null)
    return
  }

  gradesStatus.value = 'pending'

  try {
    const result = await listGrades({
      path: { study_year_code: selectedCode.value }
    })
    if (requestId !== gradesRequestId) {
      return
    }
    gradesData.value = {
      studyYear: result.study_year,
      items: result.items
    }
    gradesStatus.value = 'success'
    syncSelectionFromRoute()
  } catch {
    if (requestId !== gradesRequestId) {
      return
    }
    gradesData.value = { studyYear: null, items: [] }
    gradesStatus.value = 'error'
    setSelectedGradeCode(null)
  }
}

watch([isInitialized, selectedCode], () => {
  void loadGrades()
}, { immediate: true })

watch(routeGradeCode, (gradeCode) => {
  if (!gradeCode) {
    setSelectedGradeCode(null)
    return
  }
  if (gradesStatus.value === 'success') {
    syncSelectionFromRoute()
    return
  }
  setSelectedGradeCode(gradeCode)
}, { immediate: true })

function onGradeSelect(value: string | undefined): void {
  if (!value) {
    return
  }

  setSelectedGradeCode(value)

  if (routeGradeCode.value) {
    void navigateTo({
      name: route.name ?? undefined,
      params: { ...route.params, gradeId: value },
      query: route.query
    })
    return
  }

  void navigateTo(`/grades/${value}/schedules`)
}
</script>

<template>
  <USelect
    :model-value="selectedGradeCode ?? undefined"
    :items="gradeItems"
    :placeholder="t('gradeSchedules.gradePicker.placeholder')"
    :aria-label="t('gradeSchedules.gradePicker.label')"
    :loading="gradesStatus === 'pending'"
    :disabled="gradesStatus === 'pending' || gradeItems.length === 0"
    class="w-80"
    @update:model-value="onGradeSelect"
  >
    <template #default>
      <span
        v-if="selectedGrade"
        class="flex min-w-0 items-center gap-1.5"
      >
        <span class="shrink-0 font-semibold text-highlighted">
          {{ t('gradeSchedules.gradePicker.selectedLabel') }}
        </span>
        <span class="truncate">
          {{ t('gradeSchedules.gradePicker.optionLabel', {
            name: selectedGrade.name,
            code: selectedGrade.code
          }) }}
        </span>
      </span>
      <span v-else class="text-dimmed">
        {{ t('gradeSchedules.gradePicker.placeholder') }}
      </span>
    </template>
  </USelect>
</template>

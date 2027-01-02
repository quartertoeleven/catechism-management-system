<script setup lang="ts">
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createStudent,
  listStudyYears
} from '~/generated-client'
import StudentCreatePersonalFields from '~/components/students/StudentCreatePersonalFields.vue'
import type { StudentCreateFormState } from '~/types/student-profile'
import { studentDateKey } from '~/utils/student'
import { createStudentCreateSchema } from '~/utils/student-create-form'

const emit = defineEmits<{
  created: [code: string]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()
const { selectedCode } = useSelectedStudyYear()

const NOT_FOUND_STATUS = 404
const CONFLICT_STATUS = 409
const UNPROCESSABLE_STATUS = 422
const STUDY_YEAR_READONLY_DETAIL = 'study_year_readonly'

const { data: studyYearsData } = useAsyncData(
  'study-years',
  () => listStudyYears({}),
  { default: () => ({ items: [] }) }
)

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)

function createInitialState(): StudentCreateFormState {
  return {
    saintName: '',
    fullName: '',
    gender: undefined,
    dateOfBirth: undefined
  }
}

const state = shallowReactive<StudentCreateFormState>(createInitialState())

const schema = computed(() => createStudentCreateSchema(t))

type Schema = ReturnType<typeof createStudentCreateSchema>['_output']

const studyYears = computed(() => studyYearsData.value?.items ?? [])

const resolvedStudyYear = computed(() => {
  const code = selectedCode.value
  if (code) {
    const selected = studyYears.value.find(year => year.code === code)
    if (selected) {
      return selected
    }
  }
  return studyYears.value.find(year => year.is_current) ?? null
})

const resolvedStudyYearCode = computed(() => (
  resolvedStudyYear.value?.code ?? selectedCode.value ?? null
))

const studyYearLabel = computed(() => {
  const studyYear = resolvedStudyYear.value
  if (studyYear) {
    return `${studyYear.name} (${studyYear.code})`
  }
  return selectedCode.value
    ?? t('dictionary.students.createDialog.currentStudyYear')
})

const canSubmit = computed(() => !submitting.value)

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  Object.assign(state, createInitialState())
})

function errorStatus(error: unknown): number | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const { statusCode, status } = error as {
    statusCode?: number
    status?: number
  }
  return statusCode ?? status
}

function errorDetail(error: unknown): string | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const record = error as {
    detail?: unknown
    data?: { detail?: unknown }
  }
  if (typeof record.detail === 'string') {
    return record.detail
  }
  if (typeof record.data?.detail === 'string') {
    return record.data.detail
  }
  return undefined
}

async function onSubmit(event: FormSubmitEvent<Schema>): Promise<void> {
  if (submitting.value) {
    return
  }

  submitting.value = true

  try {
    const created = await createStudent({
      body: {
        study_year_code: resolvedStudyYearCode.value,
        saint_name: event.data.saintName.trim() || null,
        full_name: event.data.fullName.trim(),
        gender: event.data.gender,
        date_of_birth: studentDateKey(event.data.dateOfBirth) || null
      }
    })

    toast.add({
      title: t('dictionary.students.createDialog.successTitle'),
      description: t('dictionary.students.createDialog.success', {
        code: created.code
      }),
      color: 'success'
    })

    open.value = false
    emit('created', created.code)
  } catch (error) {
    const status = errorStatus(error)
    const detail = errorDetail(error)

    if (status === CONFLICT_STATUS || detail === STUDY_YEAR_READONLY_DETAIL) {
      toast.add({
        title: t('dictionary.students.createDialog.readonlyTitle'),
        description: t('dictionary.students.createDialog.readonly'),
        color: 'error'
      })
      return
    }

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('dictionary.students.createDialog.studyYearNotFound'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('dictionary.students.createDialog.error'),
      description: status === UNPROCESSABLE_STATUS
        ? t('dictionary.students.createDialog.invalid')
        : undefined,
      color: 'error'
    })
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <UModal
    v-model:open="open"
    :title="t('dictionary.students.createDialog.title')"
    :description="t('dictionary.students.createDialog.description')"
    :dismissible="!submitting"
    :close="!submitting"
    :ui="{ description: 'mt-0.5 text-muted text-sm' }"
  >
    <template #body>
      <UForm
        ref="formRef"
        :schema="schema"
        :state="state"
        :disabled="submitting"
        class="space-y-4"
        @submit="onSubmit"
      >
        <UFormField
          :label="t('dictionary.students.createDialog.studyYear')"
          name="studyYear"
        >
          <UInput
            :model-value="studyYearLabel"
            disabled
            class="w-full"
          />
        </UFormField>

        <UAlert
          v-if="resolvedStudyYear?.is_readonly"
          color="warning"
          variant="subtle"
          :title="t('dictionary.students.createDialog.readonlyTitle')"
          :description="t('dictionary.students.createDialog.readonly')"
        />

        <p class="text-xs text-muted">
          {{ t('dictionary.students.createDialog.codeHint') }}
        </p>

        <StudentCreatePersonalFields v-model:state="state" />
      </UForm>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.students.createDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('dictionary.students.createDialog.submit')"
          color="primary"
          variant="solid"
          type="button"
          :loading="submitting"
          :disabled="!canSubmit"
          @click="formRef?.submit()"
        />
      </div>
    </template>
  </UModal>
</template>

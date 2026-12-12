<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createStudyYear,
  getStudyYear,
  updateStudyYear,
  type StudyYearDetailResponse
} from '~/generated-client'
import {
  STUDY_YEAR_CODE_MAX_LENGTH,
  STUDY_YEAR_CODE_PATTERN,
  STUDY_YEAR_NAME_MAX_LENGTH
} from '~/utils/study-year'

const props = defineProps<{
  studyYearId: string | null
}>()

const emit = defineEmits<{
  saved: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const CONFLICT_STATUS = 409
const NOT_FOUND_STATUS = 404

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const loadingDetail = ref(false)
const detailError = ref(false)
const detail = ref<StudyYearDetailResponse | null>(null)
const serverCodeError = ref<string>()

const isEdit = computed(() => props.studyYearId !== null)

const state = reactive({
  code: '',
  name: ''
})

const schema = computed(() => z.object({
  code: z.string()
    .trim()
    .min(1, t('studyYears.form.validation.codeRequired'))
    .max(
      STUDY_YEAR_CODE_MAX_LENGTH,
      t('studyYears.form.validation.codeMax', {
        max: STUDY_YEAR_CODE_MAX_LENGTH
      })
    )
    .regex(
      STUDY_YEAR_CODE_PATTERN,
      t('studyYears.form.validation.codeInvalid')
    )
    .transform(value => value.toUpperCase()),
  name: z.string()
    .trim()
    .min(1, t('studyYears.form.validation.nameRequired'))
    .max(
      STUDY_YEAR_NAME_MAX_LENGTH,
      t('studyYears.form.validation.nameMax', {
        max: STUDY_YEAR_NAME_MAX_LENGTH
      })
    )
}))

type Schema = z.output<typeof schema.value>

const title = computed(() => isEdit.value
  ? t('studyYears.form.editTitle')
  : t('studyYears.form.title'))

const description = computed(() => isEdit.value
  ? t('studyYears.form.editDescription')
  : t('studyYears.form.description'))

const submitLabel = computed(() => isEdit.value
  ? t('studyYears.form.save')
  : t('studyYears.form.submit'))

const canSubmit = computed(() => !submitting.value
  && !loadingDetail.value
  && !detailError.value)

function resetForm(): void {
  state.code = ''
  state.name = ''
  serverCodeError.value = undefined
}

function fillForm(value: StudyYearDetailResponse): void {
  state.code = value.code
  state.name = value.name
}

async function loadDetail(studyYearId: string): Promise<void> {
  loadingDetail.value = true
  detailError.value = false
  detail.value = null

  try {
    const result = await getStudyYear({
      path: { study_year_id: studyYearId }
    })
    detail.value = result
    fillForm(result)
  } catch {
    detailError.value = true
  } finally {
    loadingDetail.value = false
  }
}

function retryLoad(): void {
  if (props.studyYearId === null) {
    return
  }
  void loadDetail(props.studyYearId)
}

watch([open, () => props.studyYearId], ([isOpen, studyYearId]) => {
  if (!isOpen) {
    return
  }

  detail.value = null
  detailError.value = false
  resetForm()

  if (studyYearId !== null) {
    void loadDetail(studyYearId)
  }
})

watch(() => state.code, (value) => {
  const normalized = value.toUpperCase()
  if (normalized !== value) {
    state.code = normalized
  }
  serverCodeError.value = undefined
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

async function onSubmit(event: FormSubmitEvent<Schema>) {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true
  serverCodeError.value = undefined

  try {
    if (isEdit.value && props.studyYearId !== null) {
      const updated = await updateStudyYear({
        path: { study_year_id: props.studyYearId },
        body: {
          name: event.data.name
        }
      })

      toast.add({
        title: t('studyYears.form.updateSuccessTitle'),
        description: t('studyYears.form.updateSuccess', {
          name: updated.name
        }),
        color: 'success'
      })
    } else {
      const created = await createStudyYear({
        body: {
          code: event.data.code,
          name: event.data.name
        }
      })

      toast.add({
        title: t('studyYears.form.successTitle'),
        description: t('studyYears.form.success', {
          name: created.name
        }),
        color: 'success'
      })
    }

    open.value = false
    emit('saved')
  } catch (error) {
    const status = errorStatus(error)

    if (!isEdit.value && status === CONFLICT_STATUS) {
      serverCodeError.value = t('studyYears.form.duplicateCode')
      return
    }

    toast.add({
      title: isEdit.value
        ? t('studyYears.form.updateError')
        : t('studyYears.form.error'),
      description: status === NOT_FOUND_STATUS
        ? t('studyYears.form.notFound')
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
    :title="title"
    :description="description"
    :ui="{ description: 'mt-0.5 text-muted text-sm' }"
  >
    <template #body>
      <div
        v-if="isEdit && loadingDetail"
        class="space-y-4"
      >
        <div class="space-y-2">
          <USkeleton class="h-4 w-16" />
          <USkeleton class="h-8 w-full" />
        </div>

        <div class="space-y-2">
          <USkeleton class="h-4 w-16" />
          <USkeleton class="h-8 w-full" />
        </div>

        <div class="grid grid-cols-1 gap-3 rounded-lg border border-default p-3 sm:grid-cols-2">
          <div class="space-y-2">
            <USkeleton class="h-3 w-16" />
            <USkeleton class="h-4 w-40" />
          </div>
          <div class="space-y-2">
            <USkeleton class="h-3 w-24" />
            <USkeleton class="h-4 w-40" />
          </div>
        </div>
      </div>

      <UAlert
        v-else-if="isEdit && detailError"
        color="error"
        variant="subtle"
        :title="t('studyYears.form.detailError')"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('studyYears.retry')"
            @click="retryLoad"
          />
        </template>
      </UAlert>

      <div
        v-else
        class="space-y-4"
      >
        <UForm
          ref="formRef"
          :schema="schema"
          :state="state"
          :disabled="submitting"
          class="space-y-4"
          @submit="onSubmit"
        >
          <UFormField
            :label="t('studyYears.columns.code')"
            name="code"
            required
            :error="serverCodeError"
          >
            <UInput
              v-model="state.code"
              :placeholder="t('studyYears.form.codePlaceholder')"
              class="w-full"
              :disabled="isEdit"
            />
          </UFormField>

          <UFormField
            :label="t('studyYears.columns.name')"
            name="name"
            required
          >
            <UInput
              v-model="state.name"
              :placeholder="t('studyYears.form.namePlaceholder')"
              class="w-full"
            />
          </UFormField>
        </UForm>

        <AuditTrail
          v-if="isEdit && detail"
          :created-at="detail.created_at"
          :created-by="detail.created_by"
          :created-by-name="detail.created_by_name"
          :updated-at="detail.updated_at"
          :updated-by="detail.updated_by"
          :updated-by-name="detail.updated_by_name"
        />
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('studyYears.form.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="submitLabel"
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

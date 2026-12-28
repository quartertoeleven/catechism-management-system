<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createStudyYear,
  getStudyYear,
  restoreStudyYear,
  updateStudyYear,
  type StudyYearDetailResponse
} from '~/generated-client'
import {
  STUDY_YEAR_CODE_MAX_LENGTH,
  STUDY_YEAR_CODE_PATTERN,
  STUDY_YEAR_NAME_MAX_LENGTH
} from '~/utils/study-year'

const props = defineProps<{
  studyYearCode: string | null
}>()

const emit = defineEmits<{
  saved: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const CONFLICT_STATUS = 409
const NOT_FOUND_STATUS = 404
const STUDY_YEAR_CODE_EXISTS_AS_SOFT_DELETED_DETAIL = 'study_year_code_exists_as_soft_deleted'

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const restoring = ref(false)
const loadingDetail = ref(false)
const detailError = ref(false)
const detail = ref<StudyYearDetailResponse | null>(null)
const serverCodeError = ref<string>()
const restoreTarget = ref<{ code: string, studyYearName: string } | null>(null)

const isEdit = computed(() => props.studyYearCode !== null)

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

const showingRestorePrompt = computed(() => restoreTarget.value !== null)

const modalTitle = computed(() => showingRestorePrompt.value
  ? t('studyYears.form.restorePrompt.title')
  : title.value)

const modalDescription = computed(() => showingRestorePrompt.value
  ? undefined
  : description.value)

const canSubmit = computed(() => !submitting.value
  && !restoring.value
  && !loadingDetail.value
  && !detailError.value)

function resetForm(): void {
  state.code = ''
  state.name = ''
  serverCodeError.value = undefined
  restoreTarget.value = null
}

function fillForm(value: StudyYearDetailResponse): void {
  state.code = value.code
  state.name = value.name
}

async function loadDetail(studyYearCode: string): Promise<void> {
  loadingDetail.value = true
  detailError.value = false
  detail.value = null

  try {
    const result = await getStudyYear({
      path: { study_year_code: studyYearCode }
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
  if (props.studyYearCode === null) {
    return
  }
  void loadDetail(props.studyYearCode)
}

watch([open, () => props.studyYearCode], ([isOpen, studyYearCode]) => {
  if (!isOpen) {
    return
  }

  detail.value = null
  detailError.value = false
  resetForm()

  if (studyYearCode !== null) {
    void loadDetail(studyYearCode)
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

function errorField(error: unknown, key: string): string | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const payload = error as Record<string, unknown>
  const value = payload[key]
  if (typeof value === 'string') {
    return value
  }
  const data = payload.data
  if (typeof data !== 'object' || data === null) {
    return undefined
  }
  const nested = (data as Record<string, unknown>)[key]
  return typeof nested === 'string' ? nested : undefined
}

function cancelRestore(): void {
  if (restoring.value) {
    return
  }
  restoreTarget.value = null
  serverCodeError.value = t('studyYears.form.duplicateCode')
}

async function confirmRestore(): Promise<void> {
  const target = restoreTarget.value
  if (!target || restoring.value) {
    return
  }
  restoring.value = true

  try {
    const restored = await restoreStudyYear({
      path: { study_year_code: target.code }
    })

    toast.add({
      title: t('studyYears.form.restorePrompt.successTitle'),
      description: t('studyYears.form.restorePrompt.success', {
        name: restored.name
      }),
      color: 'success'
    })

    restoreTarget.value = null
    open.value = false
    emit('saved')
  } catch (error) {
    const status = errorStatus(error)
    toast.add({
      title: t('studyYears.form.restorePrompt.error'),
      description: status === NOT_FOUND_STATUS
        ? t('studyYears.form.restorePrompt.notFound')
        : undefined,
      color: 'error'
    })
  } finally {
    restoring.value = false
  }
}

async function onSubmit(event: FormSubmitEvent<Schema>) {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true
  serverCodeError.value = undefined

  try {
    if (isEdit.value && props.studyYearCode !== null) {
      const updated = await updateStudyYear({
        path: { study_year_code: props.studyYearCode },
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
    const detail = errorField(error, 'detail')

    if (
      !isEdit.value
      && status === CONFLICT_STATUS
      && detail === STUDY_YEAR_CODE_EXISTS_AS_SOFT_DELETED_DETAIL
    ) {
      restoreTarget.value = {
        code: event.data.code,
        studyYearName: errorField(error, 'study_year_name') ?? ''
      }
      return
    }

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
    :title="modalTitle"
    :description="modalDescription"
    :dismissible="!submitting && !restoring"
    :close="!submitting && !restoring"
    :ui="{ description: 'mt-0.5 text-muted text-sm' }"
  >
    <template #body>
      <div
        v-if="restoreTarget"
        class="space-y-3"
      >
        <i18n-t
          keypath="studyYears.form.restorePrompt.description"
          tag="p"
          class="text-sm text-default"
        >
          <template #code>
            <span class="font-semibold">{{ restoreTarget.code }}</span>
          </template>
          <template #name>
            <span class="font-semibold">{{ restoreTarget.studyYearName }}</span>
          </template>
        </i18n-t>
        <p class="text-sm text-muted">
          {{ t('studyYears.form.restorePrompt.asIs') }}
        </p>
      </div>

      <div
        v-else-if="isEdit && loadingDetail"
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
      <div
        v-if="restoreTarget"
        class="flex w-full justify-end gap-2"
      >
        <UButton
          :label="t('studyYears.form.restorePrompt.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="restoring"
          @click="cancelRestore"
        />
        <UButton
          :label="t('studyYears.form.restorePrompt.confirm')"
          color="primary"
          variant="solid"
          :loading="restoring"
          :disabled="restoring"
          @click="confirmRestore"
        />
      </div>

      <div
        v-else
        class="flex w-full justify-end gap-2"
      >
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

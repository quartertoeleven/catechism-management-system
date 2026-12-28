<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createScheduleActivityType,
  getScheduleActivityType,
  restoreScheduleActivityType,
  updateScheduleActivityType,
  type ScheduleActivityTypeDetailResponse
} from '~/generated-client'
import { HEX_COLOR_PATTERN } from '~/utils/color'
import {
  SCHEDULE_ACTIVITY_TYPE_CODE_MAX_LENGTH,
  SCHEDULE_ACTIVITY_TYPE_CODE_PATTERN,
  SCHEDULE_ACTIVITY_TYPE_NAME_MAX_LENGTH
} from '~/utils/schedule-activity-type'

const props = defineProps<{
  activityTypeCode: string | null
}>()

const emit = defineEmits<{
  saved: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const CONFLICT_STATUS = 409
const NOT_FOUND_STATUS = 404
const ACTIVITY_TYPE_CODE_EXISTS_AS_SOFT_DELETED_DETAIL = 'schedule_activity_type_code_exists_as_soft_deleted'

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const restoring = ref(false)
const loadingDetail = ref(false)
const detailError = ref(false)
const detail = ref<ScheduleActivityTypeDetailResponse | null>(null)
const serverCodeError = ref<string>()
const restoreTarget = ref<{ code: string, activityTypeName: string } | null>(null)

const isEdit = computed(() => props.activityTypeCode !== null)

const state = reactive({
  code: '',
  name: '',
  color: ''
})

const schema = computed(() => z.object({
  code: z.string()
    .trim()
    .min(1, t('scheduleActivityTypes.form.validation.codeRequired'))
    .max(
      SCHEDULE_ACTIVITY_TYPE_CODE_MAX_LENGTH,
      t('scheduleActivityTypes.form.validation.codeMax', {
        max: SCHEDULE_ACTIVITY_TYPE_CODE_MAX_LENGTH
      })
    )
    .regex(
      SCHEDULE_ACTIVITY_TYPE_CODE_PATTERN,
      t('scheduleActivityTypes.form.validation.codeInvalid')
    )
    .transform(value => value.toUpperCase()),
  name: z.string()
    .trim()
    .min(1, t('scheduleActivityTypes.form.validation.nameRequired'))
    .max(
      SCHEDULE_ACTIVITY_TYPE_NAME_MAX_LENGTH,
      t('scheduleActivityTypes.form.validation.nameMax', {
        max: SCHEDULE_ACTIVITY_TYPE_NAME_MAX_LENGTH
      })
    ),
  color: z.string()
    .trim()
    .refine(
      value => value === '' || HEX_COLOR_PATTERN.test(value),
      t('scheduleActivityTypes.form.validation.colorInvalid')
    )
    .transform(value => value === ''
      ? null
      : value.replace(/^#/, '').toLowerCase())
}))

type Schema = z.output<typeof schema.value>

const title = computed(() => isEdit.value
  ? t('scheduleActivityTypes.form.editTitle')
  : t('scheduleActivityTypes.form.title'))

const description = computed(() => isEdit.value
  ? t('scheduleActivityTypes.form.editDescription')
  : t('scheduleActivityTypes.form.description'))

const submitLabel = computed(() => isEdit.value
  ? t('scheduleActivityTypes.form.save')
  : t('scheduleActivityTypes.form.submit'))

const showingRestorePrompt = computed(() => restoreTarget.value !== null)

const modalTitle = computed(() => showingRestorePrompt.value
  ? t('scheduleActivityTypes.form.restorePrompt.title')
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
  state.color = ''
  serverCodeError.value = undefined
  restoreTarget.value = null
}

function fillForm(value: ScheduleActivityTypeDetailResponse): void {
  state.code = value.code
  state.name = value.name
  state.color = value.color ?? ''
}

async function loadDetail(activityTypeCode: string): Promise<void> {
  loadingDetail.value = true
  detailError.value = false
  detail.value = null

  try {
    const result = await getScheduleActivityType({
      path: { activity_type_code: activityTypeCode }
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
  if (props.activityTypeCode === null) {
    return
  }
  void loadDetail(props.activityTypeCode)
}

watch([open, () => props.activityTypeCode], ([isOpen, activityTypeCode]) => {
  if (!isOpen) {
    return
  }

  detail.value = null
  detailError.value = false
  resetForm()

  if (activityTypeCode !== null) {
    void loadDetail(activityTypeCode)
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
  serverCodeError.value = t('scheduleActivityTypes.form.duplicateCode')
}

async function confirmRestore(): Promise<void> {
  const target = restoreTarget.value
  if (!target || restoring.value) {
    return
  }
  restoring.value = true

  try {
    const restored = await restoreScheduleActivityType({
      path: { activity_type_code: target.code }
    })

    toast.add({
      title: t('scheduleActivityTypes.form.restorePrompt.successTitle'),
      description: t('scheduleActivityTypes.form.restorePrompt.success', {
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
      title: t('scheduleActivityTypes.form.restorePrompt.error'),
      description: status === NOT_FOUND_STATUS
        ? t('scheduleActivityTypes.form.restorePrompt.notFound')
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
    if (isEdit.value && props.activityTypeCode !== null) {
      const updated = await updateScheduleActivityType({
        path: { activity_type_code: props.activityTypeCode },
        body: {
          name: event.data.name,
          color: event.data.color
        }
      })

      toast.add({
        title: t('scheduleActivityTypes.form.updateSuccessTitle'),
        description: t('scheduleActivityTypes.form.updateSuccess', {
          name: updated.name
        }),
        color: 'success'
      })
    } else {
      const created = await createScheduleActivityType({
        body: {
          code: event.data.code,
          name: event.data.name,
          color: event.data.color
        }
      })

      toast.add({
        title: t('scheduleActivityTypes.form.successTitle'),
        description: t('scheduleActivityTypes.form.success', {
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
      && detail === ACTIVITY_TYPE_CODE_EXISTS_AS_SOFT_DELETED_DETAIL
    ) {
      restoreTarget.value = {
        code: event.data.code,
        activityTypeName: errorField(error, 'activity_type_name') ?? ''
      }
      return
    }

    if (!isEdit.value && status === CONFLICT_STATUS) {
      serverCodeError.value = t('scheduleActivityTypes.form.duplicateCode')
      return
    }

    toast.add({
      title: isEdit.value
        ? t('scheduleActivityTypes.form.updateError')
        : t('scheduleActivityTypes.form.error'),
      description: status === NOT_FOUND_STATUS
        ? t('scheduleActivityTypes.form.notFound')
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
          keypath="scheduleActivityTypes.form.restorePrompt.description"
          tag="p"
          class="text-sm text-default"
        >
          <template #code>
            <span class="font-semibold">{{ restoreTarget.code }}</span>
          </template>
          <template #name>
            <span class="font-semibold">{{ restoreTarget.activityTypeName }}</span>
          </template>
        </i18n-t>
        <p class="text-sm text-muted">
          {{ t('scheduleActivityTypes.form.restorePrompt.asIs') }}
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

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="space-y-2">
            <USkeleton class="h-4 w-16" />
            <USkeleton class="h-8 w-full" />
          </div>
          <div class="space-y-2">
            <USkeleton class="h-4 w-16" />
            <USkeleton class="h-8 w-full" />
          </div>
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
        :title="t('scheduleActivityTypes.form.detailError')"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('scheduleActivityTypes.retry')"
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
            :label="t('scheduleActivityTypes.columns.code')"
            name="code"
            required
            :error="serverCodeError"
          >
            <UInput
              v-model="state.code"
              :placeholder="t('scheduleActivityTypes.form.codePlaceholder')"
              class="w-full"
              :disabled="isEdit"
            />
          </UFormField>

          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <UFormField
              :label="t('scheduleActivityTypes.columns.name')"
              name="name"
              required
            >
              <UInput
                v-model="state.name"
                :placeholder="t('scheduleActivityTypes.form.namePlaceholder')"
                class="w-full"
              />
            </UFormField>

            <UFormField
              :label="t('scheduleActivityTypes.columns.color')"
              name="color"
            >
              <ColorPickerInput
                v-model="state.color"
                :disabled="submitting"
              />
            </UFormField>
          </div>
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
          :label="t('scheduleActivityTypes.form.restorePrompt.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="restoring"
          @click="cancelRestore"
        />
        <UButton
          :label="t('scheduleActivityTypes.form.restorePrompt.confirm')"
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
          :label="t('scheduleActivityTypes.form.cancel')"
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

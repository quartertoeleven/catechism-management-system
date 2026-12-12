<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createScheduleActivityType,
  type CreateScheduleActivityTypeResponse
} from '~/generated-client'
import { HEX_COLOR_PATTERN } from '~/utils/color'
import {
  SCHEDULE_ACTIVITY_TYPE_CODE_MAX_LENGTH,
  SCHEDULE_ACTIVITY_TYPE_CODE_PATTERN,
  SCHEDULE_ACTIVITY_TYPE_NAME_MAX_LENGTH
} from '~/utils/schedule-activity-type'

const emit = defineEmits<{
  created: [activityType: CreateScheduleActivityTypeResponse]
}>()

const { t } = useI18n()
const toast = useToast()

const CONFLICT_STATUS = 409

const open = ref(false)
const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const serverCodeError = ref<string>()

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

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  state.code = ''
  state.name = ''
  state.color = ''
  serverCodeError.value = undefined
})

watch(() => state.code, () => {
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
  submitting.value = true
  serverCodeError.value = undefined

  try {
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

    open.value = false
    emit('created', created)
  } catch (error) {
    if (errorStatus(error) === CONFLICT_STATUS) {
      serverCodeError.value = t('scheduleActivityTypes.form.duplicateCode')
      return
    }

    toast.add({
      title: t('scheduleActivityTypes.form.error'),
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
    :title="t('scheduleActivityTypes.form.title')"
    :description="t('scheduleActivityTypes.form.description')"
    :ui="{ description: 'mt-0 text-muted text-sm ' }"
  >
    <UButton
      :label="t('scheduleActivityTypes.add')"
      icon="i-lucide-plus"
    />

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
          :label="t('scheduleActivityTypes.columns.code')"
          name="code"
          required
          :error="serverCodeError"
        >
          <UInput
            v-model="state.code"
            :placeholder="t('scheduleActivityTypes.form.codePlaceholder')"
            class="w-full"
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
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('scheduleActivityTypes.form.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('scheduleActivityTypes.form.submit')"
          color="primary"
          variant="solid"
          type="button"
          :loading="submitting"
          @click="formRef?.submit()"
        />
      </div>
    </template>
  </UModal>
</template>

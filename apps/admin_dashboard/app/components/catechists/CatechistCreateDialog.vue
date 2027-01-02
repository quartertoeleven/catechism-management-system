<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import { createCatechist } from '~/generated-client'
import type { CatechistPersonalFormState } from '~/types/catechist-profile'
import {
  CATECHIST_CODE_PREFIX,
  CATECHIST_CODE_SUFFIX_PATTERN,
  catechistCodeSuffixMaxLength,
  catechistDateKey,
  catechistDayMonthKey,
  catechistPatronSaintDayParts,
  composeCatechistCode
} from '~/utils/catechist'
import { createCatechistPersonalSchema } from '~/utils/catechist-personal-form'

const emit = defineEmits<{
  created: [code: string]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const CONFLICT_STATUS = 409
const UNPROCESSABLE_STATUS = 422

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const serverCodeError = ref<string>()

interface CreateFormState extends CatechistPersonalFormState {
  code: string
}

function createInitialState(): CreateFormState {
  return {
    code: '',
    titleCode: undefined,
    saintName: '',
    lastName: '',
    middleName: '',
    firstName: '',
    gender: undefined,
    dateOfBirth: undefined,
    patronSaintDay: ''
  }
}

const state = shallowReactive<CreateFormState>(createInitialState())

const suffixMaxLength = computed(() => catechistCodeSuffixMaxLength())

const schema = computed(() => createCatechistPersonalSchema(t).extend({
  code: z.string()
    .trim()
    .min(1, t('dictionary.catechists.createDialog.validation.codeRequired'))
    .max(
      suffixMaxLength.value,
      t('dictionary.catechists.createDialog.validation.codeMax', {
        max: suffixMaxLength.value
      })
    )
    .regex(
      CATECHIST_CODE_SUFFIX_PATTERN,
      t('dictionary.catechists.createDialog.validation.codeInvalid')
    )
}))

type Schema = z.output<typeof schema.value>

const canSubmit = computed(() => !submitting.value)

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  Object.assign(state, createInitialState())
  serverCodeError.value = undefined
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
  serverCodeError.value = undefined

  const code = composeCatechistCode(event.data.code.toUpperCase())
  const { day, month } = catechistPatronSaintDayParts(
    catechistDayMonthKey(event.data.patronSaintDay)
  )

  try {
    const created = await createCatechist({
      body: {
        code,
        title_code: event.data.titleCode,
        saint_name: event.data.saintName.trim() || null,
        last_name: event.data.lastName.trim(),
        middle_name: event.data.middleName.trim() || null,
        first_name: event.data.firstName.trim(),
        gender: event.data.gender,
        date_of_birth: catechistDateKey(event.data.dateOfBirth) || null,
        patron_saint_day: day,
        patron_saint_month: month
      }
    })

    toast.add({
      title: t('dictionary.catechists.createDialog.successTitle'),
      description: t('dictionary.catechists.createDialog.success', {
        code: created.code
      }),
      color: 'success'
    })

    open.value = false
    emit('created', created.code)
  } catch (error) {
    const status = errorStatus(error)
    const detail = errorDetail(error)

    if (
      status === CONFLICT_STATUS
      || detail === 'catechist_code_already_exists'
    ) {
      serverCodeError.value = t('dictionary.catechists.createDialog.duplicateCode')
      return
    }

    toast.add({
      title: t('dictionary.catechists.createDialog.error'),
      description: status === UNPROCESSABLE_STATUS
        ? t('dictionary.catechists.createDialog.invalid')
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
    :title="t('dictionary.catechists.createDialog.title')"
    :description="t('dictionary.catechists.createDialog.description')"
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
          :label="t('dictionary.catechists.createDialog.code')"
          name="code"
          required
          :error="serverCodeError"
        >
          <UFieldGroup class="flex w-full">
            <span class="inline-flex shrink-0 items-center rounded-s-md bg-elevated px-2.5 py-1.5 font-mono text-base/5 text-muted ring ring-inset ring-accented">
              {{ CATECHIST_CODE_PREFIX }}
            </span>
            <UInput
              v-model="state.code"
              :placeholder="t('dictionary.catechists.createDialog.codePlaceholder')"
              class="w-full flex-1 font-mono"
            />
          </UFieldGroup>
        </UFormField>

        <CatechistsCatechistPersonalFields v-model:state="state" />
      </UForm>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.catechists.createDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('dictionary.catechists.createDialog.submit')"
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

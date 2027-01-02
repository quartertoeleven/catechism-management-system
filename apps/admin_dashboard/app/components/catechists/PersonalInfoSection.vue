<script setup lang="ts">
import type { FormSubmitEvent } from '@nuxt/ui'
import type {
  CatechistPersonalFormState,
  CatechistPersonalInfo
} from '~/types/catechist-profile'
import {
  catechistDateKey,
  catechistDayMonthKey,
  formatCatechistDate,
  formatCatechistDayMonth,
  parseCatechistDate
} from '~/utils/catechist'
import { createCatechistPersonalSchema } from '~/utils/catechist-personal-form'

const props = defineProps<{
  code: string
  personal: CatechistPersonalInfo
}>()

const emit = defineEmits<{
  save: [value: CatechistPersonalInfo, done: (success: boolean) => void]
}>()

const { t } = useI18n()

const formId = 'catechist-personal-info-form'

const editing = ref(false)
const submitting = ref(false)

function createFormState(personal: CatechistPersonalInfo): CatechistPersonalFormState {
  return {
    titleCode: personal.titleCode,
    saintName: personal.saintName,
    lastName: personal.lastName,
    middleName: personal.middleName,
    firstName: personal.firstName,
    gender: personal.gender,
    dateOfBirth: parseCatechistDate(personal.dateOfBirth),
    patronSaintDay: formatCatechistDayMonth(personal.patronSaintDay)
  }
}

const draft = shallowReactive(createFormState(props.personal))

const schema = computed(() => createCatechistPersonalSchema(t))

type Schema = ReturnType<typeof createCatechistPersonalSchema>['_output']

const readOnlyRows = computed(() => {
  const personal = props.personal
  const field = (label: string, value: string, mono = false) => ({
    label,
    value,
    mono
  })

  return [
    [
      field(
        t('dictionary.catechists.profile.personal.fields.code'),
        props.code,
        true
      ),
      field(
        t('dictionary.catechists.profile.personal.fields.title'),
        t(`dictionary.catechists.profile.titles.${personal.titleCode}`)
      ),
      field(
        t('dictionary.catechists.profile.personal.fields.saintName'),
        personal.saintName.trim()
      )
    ],
    [
      field(
        t('dictionary.catechists.profile.personal.fields.lastName'),
        personal.lastName.trim()
      ),
      field(
        t('dictionary.catechists.profile.personal.fields.middleName'),
        personal.middleName.trim()
      ),
      field(
        t('dictionary.catechists.profile.personal.fields.firstName'),
        personal.firstName.trim()
      )
    ],
    [
      field(
        t('dictionary.catechists.profile.personal.fields.gender'),
        t(`dictionary.catechists.profile.genders.${personal.gender}`)
      ),
      field(
        t('dictionary.catechists.profile.personal.fields.dateOfBirth'),
        formatCatechistDate(personal.dateOfBirth)
      ),
      field(
        t('dictionary.catechists.profile.personal.fields.patronSaintDay'),
        formatCatechistDayMonth(personal.patronSaintDay)
      )
    ]
  ]
})

function startEditing(): void {
  Object.assign(draft, createFormState(props.personal))
  editing.value = true
}

function cancelEditing(): void {
  editing.value = false
}

function onSubmit(event: FormSubmitEvent<Schema>): void {
  if (submitting.value) {
    return
  }

  submitting.value = true
  emit(
    'save',
    {
      titleCode: event.data.titleCode,
      saintName: event.data.saintName.trim(),
      lastName: event.data.lastName.trim(),
      middleName: event.data.middleName.trim(),
      firstName: event.data.firstName.trim(),
      gender: event.data.gender,
      dateOfBirth: catechistDateKey(event.data.dateOfBirth),
      patronSaintDay: catechistDayMonthKey(event.data.patronSaintDay)
    },
    (success) => {
      submitting.value = false
      if (success) {
        editing.value = false
      }
    }
  )
}
</script>

<template>
  <section class="space-y-4">
    <div class="flex items-center justify-between gap-4">
      <span class="flex min-w-0 items-center gap-2">
        <UIcon
          name="i-lucide-user-round"
          class="size-4 shrink-0 text-muted"
        />
        <span class="truncate text-base font-semibold text-highlighted">
          {{ t('dictionary.catechists.profile.personal.title') }}
        </span>
      </span>

      <div
        v-if="editing"
        class="flex shrink-0 items-center gap-2"
      >
        <UButton
          :label="t('dictionary.catechists.profile.cancel')"
          color="neutral"
          variant="subtle"
          size="sm"
          :disabled="submitting"
          @click="cancelEditing"
        />
        <UButton
          :label="t('dictionary.catechists.profile.save')"
          color="primary"
          variant="solid"
          size="sm"
          type="submit"
          :form="formId"
          :loading="submitting"
          :disabled="submitting"
        />
      </div>
      <UButton
        v-else
        :label="t('dictionary.catechists.profile.edit')"
        icon="i-lucide-pencil"
        color="neutral"
        variant="subtle"
        size="sm"
        class="shrink-0"
        @click="startEditing"
      />
    </div>

    <UPageCard variant="subtle">
      <UForm
        v-if="editing"
        :id="formId"
        :schema="schema"
        :state="draft"
        class="space-y-4"
        @submit="onSubmit"
      >
        <div class="grid gap-4">
          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.code')"
            name="code"
          >
            <UInput
              :model-value="code"
              disabled
              class="w-full font-mono"
            />
          </UFormField>
        </div>

        <CatechistsCatechistPersonalFields v-model:state="draft" />
      </UForm>

      <dl
        v-else
        class="space-y-4"
      >
        <div
          v-for="(row, rowIndex) in readOnlyRows"
          :key="rowIndex"
          class="grid gap-4"
          :class="{
            'sm:grid-cols-2': row.length === 2,
            'sm:grid-cols-3': row.length === 3
          }"
        >
          <div
            v-for="field in row"
            :key="field.label"
            class="min-w-0"
          >
            <dt class="text-xs font-medium text-muted">
              {{ field.label }}
            </dt>
            <dd
              class="mt-1 text-sm break-words"
              :class="field.mono
                ? 'font-mono font-medium text-highlighted'
                : field.value
                  ? 'text-highlighted'
                  : 'text-muted'"
            >
              {{ field.value || t('dictionary.catechists.profile.notUpdated') }}
            </dd>
          </div>
        </div>
      </dl>
    </UPageCard>
  </section>
</template>

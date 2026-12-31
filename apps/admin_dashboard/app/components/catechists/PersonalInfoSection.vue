<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import type { DateValue } from '@internationalized/date'
import {
  CATECHIST_GENDER_CODES,
  CATECHIST_TITLE_CODES,
  type CatechistGender,
  type CatechistPersonalInfo,
  type CatechistTitleCode
} from '~/types/catechist-profile'
import {
  catechistDateKey,
  catechistDayMonthKey,
  formatCatechistDate,
  formatCatechistDayMonth,
  isValidCatechistDayMonth,
  parseCatechistDate
} from '~/utils/catechist'

const props = defineProps<{
  code: string
  personal: CatechistPersonalInfo
}>()

const emit = defineEmits<{
  save: [value: CatechistPersonalInfo, done: (success: boolean) => void]
}>()

const { t } = useI18n()

const formId = 'catechist-personal-info-form'

interface PersonalFormState {
  titleCode: CatechistTitleCode
  saintName: string
  lastName: string
  middleName: string
  firstName: string
  gender: CatechistGender
  dateOfBirth: DateValue | undefined
  patronSaintDay: string
}

const editing = ref(false)
const submitting = ref(false)
const dateOfBirthPickerOpen = ref(false)

function createFormState(personal: CatechistPersonalInfo): PersonalFormState {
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

const titleItems = computed(() => CATECHIST_TITLE_CODES.map(value => ({
  label: t(`dictionary.catechists.profile.titles.${value}`),
  value
})))

const genderItems = computed(() => CATECHIST_GENDER_CODES.map(value => ({
  label: t(`dictionary.catechists.profile.genders.${value}`),
  value
})))

const schema = computed(() => z.object({
  titleCode: z.enum(CATECHIST_TITLE_CODES, {
    message: t('dictionary.catechists.profile.personal.validation.titleRequired')
  }),
  saintName: z.string().trim(),
  lastName: z.string()
    .trim()
    .min(1, t('dictionary.catechists.profile.personal.validation.lastNameRequired')),
  middleName: z.string().trim(),
  firstName: z.string()
    .trim()
    .min(1, t('dictionary.catechists.profile.personal.validation.firstNameRequired')),
  gender: z.enum(CATECHIST_GENDER_CODES, {
    message: t('dictionary.catechists.profile.personal.validation.genderRequired')
  }),
  dateOfBirth: z.custom<DateValue | undefined>(() => true),
  patronSaintDay: z.string()
    .trim()
    .refine(
      value => value === '' || isValidCatechistDayMonth(value),
      {
        message: t(
          'dictionary.catechists.profile.personal.validation.patronSaintDayInvalid'
        )
      }
    )
}))

type Schema = z.output<typeof schema.value>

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
  dateOfBirthPickerOpen.value = false
  editing.value = true
}

function cancelEditing(): void {
  dateOfBirthPickerOpen.value = false
  editing.value = false
}

function onPatronSaintDayInput(event: Event): void {
  const input = event.target as HTMLInputElement
  const digits = input.value.replace(/\D/g, '').slice(0, 4)
  const day = digits.slice(0, 2)
  const month = digits.slice(2, 4)
  draft.patronSaintDay = month ? `${day}/${month}` : day
  input.value = draft.patronSaintDay
}

function onSubmit(_event: FormSubmitEvent<Schema>): void {
  if (submitting.value) {
    return
  }

  dateOfBirthPickerOpen.value = false
  submitting.value = true
  emit(
    'save',
    {
      titleCode: draft.titleCode,
      saintName: draft.saintName.trim(),
      lastName: draft.lastName.trim(),
      middleName: draft.middleName.trim(),
      firstName: draft.firstName.trim(),
      gender: draft.gender,
      dateOfBirth: catechistDateKey(draft.dateOfBirth),
      patronSaintDay: catechistDayMonthKey(draft.patronSaintDay)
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

        <div class="grid gap-4 sm:grid-cols-2">
          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.title')"
            name="titleCode"
            required
          >
            <USelect
              v-model="draft.titleCode"
              :items="titleItems"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.saintName')"
            name="saintName"
          >
            <UInput
              v-model="draft.saintName"
              :placeholder="t('dictionary.catechists.profile.personal.placeholders.saintName')"
              class="w-full"
            />
          </UFormField>
        </div>

        <div class="grid gap-4 sm:grid-cols-3">
          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.lastName')"
            name="lastName"
            required
          >
            <UInput
              v-model="draft.lastName"
              :placeholder="t('dictionary.catechists.profile.personal.placeholders.lastName')"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.middleName')"
            name="middleName"
          >
            <UInput
              v-model="draft.middleName"
              :placeholder="t('dictionary.catechists.profile.personal.placeholders.middleName')"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.firstName')"
            name="firstName"
            required
          >
            <UInput
              v-model="draft.firstName"
              :placeholder="t('dictionary.catechists.profile.personal.placeholders.firstName')"
              class="w-full"
            />
          </UFormField>
        </div>

        <div class="grid gap-4 sm:grid-cols-3">
          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.gender')"
            name="gender"
            required
          >
            <USelect
              v-model="draft.gender"
              :items="genderItems"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.dateOfBirth')"
            name="dateOfBirth"
          >
            <UInputDate
              v-model="draft.dateOfBirth"
              class="w-full"
            >
              <template #trailing>
                <UPopover v-model:open="dateOfBirthPickerOpen">
                  <UButton
                    icon="i-lucide-calendar"
                    color="neutral"
                    variant="ghost"
                    size="xs"
                    type="button"
                    :aria-label="t('dictionary.catechists.profile.openDatePicker')"
                  />
                  <template #content>
                    <UCalendar
                      v-model="draft.dateOfBirth"
                      class="p-2"
                      @update:model-value="dateOfBirthPickerOpen = false"
                    />
                  </template>
                </UPopover>
              </template>
            </UInputDate>
          </UFormField>

          <UFormField
            :label="t('dictionary.catechists.profile.personal.fields.patronSaintDay')"
            name="patronSaintDay"
          >
            <UInput
              :value="draft.patronSaintDay"
              :placeholder="t('dictionary.catechists.profile.personal.placeholders.patronSaintDay')"
              maxlength="5"
              inputmode="numeric"
              class="w-full"
              @input="onPatronSaintDayInput"
            />
          </UFormField>
        </div>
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

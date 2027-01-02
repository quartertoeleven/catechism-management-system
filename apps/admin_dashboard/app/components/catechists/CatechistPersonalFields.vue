<script setup lang="ts">
import {
  CATECHIST_GENDER_CODES,
  CATECHIST_TITLE_CODES,
  type CatechistPersonalFormState
} from '~/types/catechist-profile'

const state = defineModel<CatechistPersonalFormState>('state', { required: true })

const { t } = useI18n()

const dateOfBirthPickerOpen = ref(false)

const titleItems = computed(() => CATECHIST_TITLE_CODES.map(value => ({
  label: t(`dictionary.catechists.profile.titles.${value}`),
  value
})))

const genderItems = computed(() => CATECHIST_GENDER_CODES.map(value => ({
  label: t(`dictionary.catechists.profile.genders.${value}`),
  value
})))

function onPatronSaintDayInput(event: Event): void {
  const input = event.target as HTMLInputElement
  const digits = input.value.replace(/\D/g, '').slice(0, 4)
  const day = digits.slice(0, 2)
  const month = digits.slice(2, 4)
  state.value.patronSaintDay = month ? `${day}/${month}` : day
  input.value = state.value.patronSaintDay
}
</script>

<template>
  <div class="grid gap-4 sm:grid-cols-2">
    <UFormField
      :label="t('dictionary.catechists.profile.personal.fields.title')"
      name="titleCode"
      required
    >
      <USelect
        v-model="state.titleCode"
        :items="titleItems"
        :placeholder="t('dictionary.catechists.profile.personal.fields.title')"
        class="w-full"
      />
    </UFormField>

    <UFormField
      :label="t('dictionary.catechists.profile.personal.fields.saintName')"
      name="saintName"
    >
      <UInput
        v-model="state.saintName"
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
        v-model="state.lastName"
        :placeholder="t('dictionary.catechists.profile.personal.placeholders.lastName')"
        class="w-full"
      />
    </UFormField>

    <UFormField
      :label="t('dictionary.catechists.profile.personal.fields.middleName')"
      name="middleName"
    >
      <UInput
        v-model="state.middleName"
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
        v-model="state.firstName"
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
        v-model="state.gender"
        :items="genderItems"
        :placeholder="t('dictionary.catechists.profile.personal.fields.gender')"
        class="w-full"
      />
    </UFormField>

    <UFormField
      :label="t('dictionary.catechists.profile.personal.fields.dateOfBirth')"
      name="dateOfBirth"
    >
      <UInputDate
        v-model="state.dateOfBirth"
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
                v-model="state.dateOfBirth"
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
        :value="state.patronSaintDay"
        :placeholder="t('dictionary.catechists.profile.personal.placeholders.patronSaintDay')"
        maxlength="5"
        inputmode="numeric"
        class="w-full"
        @input="onPatronSaintDayInput"
      />
    </UFormField>
  </div>
</template>

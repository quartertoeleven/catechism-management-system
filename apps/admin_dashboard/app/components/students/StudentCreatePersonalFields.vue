<script setup lang="ts">
import {
  STUDENT_GENDER_CODES,
  type StudentCreateFormState
} from '~/types/student-profile'
import {
  STUDENT_FULL_NAME_MAX_LENGTH,
  STUDENT_NAME_MAX_LENGTH
} from '~/utils/student-constants'

const state = defineModel<StudentCreateFormState>('state', { required: true })

const { t } = useI18n()

const dateOfBirthPickerOpen = ref(false)

const genderItems = computed(() => STUDENT_GENDER_CODES.map(value => ({
  label: t(`dictionary.students.profile.genders.${value}`),
  value
})))
</script>

<template>
  <div class="grid gap-4 sm:grid-cols-2">
    <UFormField
      :label="t('dictionary.students.profile.personal.fields.saintName')"
      name="saintName"
    >
      <UInput
        v-model="state.saintName"
        :placeholder="t('dictionary.students.profile.personal.placeholders.saintName')"
        :maxlength="STUDENT_NAME_MAX_LENGTH"
        class="w-full"
      />
    </UFormField>

    <UFormField
      :label="t('dictionary.students.createDialog.fullName')"
      name="fullName"
      required
    >
      <UInput
        v-model="state.fullName"
        :placeholder="t('dictionary.students.createDialog.fullNamePlaceholder')"
        :maxlength="STUDENT_FULL_NAME_MAX_LENGTH"
        class="w-full"
      />
    </UFormField>
  </div>

  <div class="grid gap-4 sm:grid-cols-2">
    <UFormField
      :label="t('dictionary.students.profile.personal.fields.gender')"
      name="gender"
      required
    >
      <USelect
        v-model="state.gender"
        :items="genderItems"
        :placeholder="t('dictionary.students.profile.personal.fields.gender')"
        class="w-full"
      />
    </UFormField>

    <UFormField
      :label="t('dictionary.students.profile.personal.fields.dateOfBirth')"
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
              :aria-label="t('dictionary.students.profile.openDatePicker')"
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
  </div>
</template>

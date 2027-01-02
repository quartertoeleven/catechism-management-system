<script setup lang="ts">
import ContactEntriesEditor from '~/components/students/ContactEntriesEditor.vue'
import type {
  ParentGuardianFormState,
  StudentContactTypeOption
} from '~/types/student-profile'
import {
  STUDENT_JOB_MAX_LENGTH,
  STUDENT_NAME_MAX_LENGTH
} from '~/utils/student-constants'

const props = withDefaults(defineProps<{
  contactTypes: StudentContactTypeOption[]
  disabled?: boolean
}>(), {
  disabled: false
})

const state = defineModel<ParentGuardianFormState>('state', { required: true })

const { t } = useI18n()
</script>

<template>
  <div class="grid gap-4 sm:grid-cols-2">
    <UFormField
      :label="t('dictionary.parentGuardians.form.fields.saintName')"
      name="saintName"
    >
      <UInput
        v-model="state.saintName"
        :placeholder="t('dictionary.parentGuardians.form.placeholders.saintName')"
        :maxlength="STUDENT_NAME_MAX_LENGTH"
        :disabled="props.disabled"
        class="w-full"
      />
    </UFormField>

    <UFormField
      :label="t('dictionary.parentGuardians.form.fields.fullName')"
      name="fullName"
      required
    >
      <UInput
        v-model="state.fullName"
        :placeholder="t('dictionary.parentGuardians.form.placeholders.fullName')"
        :maxlength="STUDENT_NAME_MAX_LENGTH"
        :disabled="props.disabled"
        class="w-full"
      />
    </UFormField>
  </div>

  <UFormField
    :label="t('dictionary.parentGuardians.form.fields.job')"
    name="job"
  >
    <UInput
      v-model="state.job"
      :placeholder="t('dictionary.parentGuardians.form.placeholders.job')"
      :maxlength="STUDENT_JOB_MAX_LENGTH"
      :disabled="props.disabled"
      class="w-full"
    />
  </UFormField>

  <UFormField
    :label="t('dictionary.parentGuardians.form.fields.note')"
    name="note"
  >
    <UTextarea
      v-model="state.note"
      :placeholder="t('dictionary.parentGuardians.form.placeholders.note')"
      :rows="3"
      :disabled="props.disabled"
      class="w-full"
    />
  </UFormField>

  <ContactEntriesEditor
    v-model:contacts="state.contacts"
    :contact-types="props.contactTypes"
    :disabled="props.disabled"
  />
</template>

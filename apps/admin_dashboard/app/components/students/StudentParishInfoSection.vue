<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import type { StudentParishInfo } from '~/types/student-profile'
import { STUDENT_PARISH_MAX_LENGTH } from '~/utils/student-constants'

const props = defineProps<{
  parish: StudentParishInfo
}>()

const emit = defineEmits<{
  save: [value: StudentParishInfo, done: (success: boolean) => void]
}>()

const { t } = useI18n()

const formId = 'student-parish-info-form'

const editing = ref(false)
const submitting = ref(false)

const draft = reactive<StudentParishInfo>({
  parish: props.parish.parish,
  parishZone: props.parish.parishZone,
  parishSubZone: props.parish.parishSubZone
})

const schema = computed(() => z.object({
  parish: z.string()
    .trim()
    .max(
      STUDENT_PARISH_MAX_LENGTH,
      t('dictionary.students.profile.parish.validation.parishMax', {
        max: STUDENT_PARISH_MAX_LENGTH
      })
    ),
  parishZone: z.string()
    .trim()
    .max(
      STUDENT_PARISH_MAX_LENGTH,
      t('dictionary.students.profile.parish.validation.parishZoneMax', {
        max: STUDENT_PARISH_MAX_LENGTH
      })
    ),
  parishSubZone: z.string()
    .trim()
    .max(
      STUDENT_PARISH_MAX_LENGTH,
      t('dictionary.students.profile.parish.validation.parishSubZoneMax', {
        max: STUDENT_PARISH_MAX_LENGTH
      })
    )
}))

type Schema = z.output<typeof schema.value>

const readOnlyFields = computed(() => [
  {
    label: t('dictionary.students.profile.parish.fields.parish'),
    value: props.parish.parish.trim()
  },
  {
    label: t('dictionary.students.profile.parish.fields.parishZone'),
    value: props.parish.parishZone.trim()
  },
  {
    label: t('dictionary.students.profile.parish.fields.parishSubZone'),
    value: props.parish.parishSubZone.trim()
  }
])

function startEditing(): void {
  draft.parish = props.parish.parish
  draft.parishZone = props.parish.parishZone
  draft.parishSubZone = props.parish.parishSubZone
  editing.value = true
}

function cancelEditing(): void {
  editing.value = false
}

function onSubmit(_event: FormSubmitEvent<Schema>): void {
  if (submitting.value) {
    return
  }

  submitting.value = true
  emit(
    'save',
    {
      parish: draft.parish.trim(),
      parishZone: draft.parishZone.trim(),
      parishSubZone: draft.parishSubZone.trim()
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
          name="i-lucide-church"
          class="size-4 shrink-0 text-muted"
        />
        <span class="truncate text-base font-semibold text-highlighted">
          {{ t('dictionary.students.profile.parish.title') }}
        </span>
      </span>

      <div
        v-if="editing"
        class="flex shrink-0 items-center gap-2"
      >
        <UButton
          :label="t('dictionary.students.profile.cancel')"
          color="neutral"
          variant="subtle"
          size="sm"
          :disabled="submitting"
          @click="cancelEditing"
        />
        <UButton
          :label="t('dictionary.students.profile.save')"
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
        :label="t('dictionary.students.profile.edit')"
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
        class="grid gap-4 sm:grid-cols-3"
        @submit="onSubmit"
      >
        <UFormField
          :label="t('dictionary.students.profile.parish.fields.parish')"
          name="parish"
        >
          <UInput
            v-model="draft.parish"
            :placeholder="t('dictionary.students.profile.parish.placeholders.parish')"
            :maxlength="STUDENT_PARISH_MAX_LENGTH"
            class="w-full"
          />
        </UFormField>

        <UFormField
          :label="t('dictionary.students.profile.parish.fields.parishZone')"
          name="parishZone"
        >
          <UInput
            v-model="draft.parishZone"
            :placeholder="t('dictionary.students.profile.parish.placeholders.parishZone')"
            :maxlength="STUDENT_PARISH_MAX_LENGTH"
            class="w-full"
          />
        </UFormField>

        <UFormField
          :label="t('dictionary.students.profile.parish.fields.parishSubZone')"
          name="parishSubZone"
        >
          <UInput
            v-model="draft.parishSubZone"
            :placeholder="t('dictionary.students.profile.parish.placeholders.parishSubZone')"
            :maxlength="STUDENT_PARISH_MAX_LENGTH"
            class="w-full"
          />
        </UFormField>
      </UForm>

      <dl
        v-else
        class="grid gap-4 sm:grid-cols-3"
      >
        <div
          v-for="field in readOnlyFields"
          :key="field.label"
          class="min-w-0"
        >
          <dt class="text-xs font-medium text-muted">
            {{ field.label }}
          </dt>
          <dd
            class="mt-1 text-sm break-words"
            :class="field.value ? 'text-highlighted' : 'text-muted'"
          >
            {{ field.value || t('dictionary.students.profile.emptyValue') }}
          </dd>
        </div>
      </dl>
    </UPageCard>
  </section>
</template>

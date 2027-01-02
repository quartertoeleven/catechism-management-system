<script setup lang="ts">
import * as z from 'zod'
import {
  addStudentParentGuardian,
  type StudentProfileResponse
} from '~/generated-client'
import ParentGuardianLinkedStudents from '~/components/students/ParentGuardianLinkedStudents.vue'
import ParentGuardianPicker from '~/components/students/ParentGuardianPicker.vue'
import ParentGuardianProfileFields from '~/components/students/ParentGuardianProfileFields.vue'
import type {
  ParentGuardianFormState,
  ParentGuardianRelation,
  StudentContactTypeOption
} from '~/types/student-profile'
import { contactEntryToPayload } from '~/utils/student-contact-form'
import { createParentGuardianSchema } from '~/utils/parent-guardian'

const props = defineProps<{
  studentCode: string
  contactTypes: StudentContactTypeOption[]
  relations: ParentGuardianRelation[]
  excludedGuardianIds: string[]
}>()

const emit = defineEmits<{
  updated: [profile: StudentProfileResponse]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const CONFLICT_STATUS = 409
const UNPROCESSABLE_STATUS = 422
const DUPLICATE_LINK_DETAIL = 'duplicate_parent_guardian_link'

type AddMode = 'existing' | 'new'

interface AddFormState extends ParentGuardianFormState {
  relationId: string
}

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const mode = ref<AddMode>('existing')
const selectedGuardianId = ref<string | null>(null)

function createEmptyGuardian(): ParentGuardianFormState {
  return {
    fullName: '',
    saintName: '',
    job: '',
    note: '',
    contacts: []
  }
}

const state = reactive<AddFormState>({
  relationId: '',
  ...createEmptyGuardian()
})

const modeItems = computed(() => [
  {
    label: t('dictionary.parentGuardians.addDialog.modes.existing'),
    value: 'existing'
  },
  {
    label: t('dictionary.parentGuardians.addDialog.modes.new'),
    value: 'new'
  }
])

const relationItems = computed(() => props.relations.map(relation => ({
  label: relation.name,
  value: relation.id
})))

const schema = computed(() => {
  const relationIdSchema = z.string()
    .min(1, t('dictionary.parentGuardians.addDialog.validation.relationRequired'))

  if (mode.value === 'new') {
    return createParentGuardianSchema(t, () => props.contactTypes).extend({
      relationId: relationIdSchema
    })
  }

  return z.object({
    relationId: relationIdSchema
  })
})

const canSubmit = computed(() => {
  if (submitting.value) {
    return false
  }
  if (mode.value === 'existing') {
    return selectedGuardianId.value !== null
  }
  return true
})

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  mode.value = 'existing'
  selectedGuardianId.value = null
  Object.assign(state, {
    relationId: '',
    ...createEmptyGuardian()
  })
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

async function onSubmit(): Promise<void> {
  if (!canSubmit.value || !state.relationId) {
    return
  }

  submitting.value = true
  try {
    const body = mode.value === 'existing'
      ? {
          relation_id: state.relationId,
          parent_guardian_id: selectedGuardianId.value
        }
      : {
          relation_id: state.relationId,
          new_parent_guardian: {
            full_name: state.fullName.trim(),
            saint_name: state.saintName.trim() || null,
            job: state.job.trim() || null,
            note: state.note.trim() || null,
            contacts: state.contacts.map(contactEntryToPayload)
          }
        }

    const result = await addStudentParentGuardian({
      path: { student_code: props.studentCode },
      body
    })

    toast.add({
      title: t('dictionary.parentGuardians.addDialog.successTitle'),
      description: mode.value === 'existing'
        ? t('dictionary.parentGuardians.addDialog.successExisting')
        : t('dictionary.parentGuardians.addDialog.successNew'),
      color: 'success'
    })

    open.value = false
    emit('updated', result)
  } catch (error) {
    const status = errorStatus(error)
    const detail = errorDetail(error)

    if (status === CONFLICT_STATUS || detail === DUPLICATE_LINK_DETAIL) {
      toast.add({
        title: t('dictionary.parentGuardians.addDialog.duplicate'),
        color: 'error'
      })
      return
    }

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('dictionary.parentGuardians.addDialog.notFound'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('dictionary.parentGuardians.addDialog.error'),
      description: status === UNPROCESSABLE_STATUS
        ? t('dictionary.parentGuardians.addDialog.invalid')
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
    :title="t('dictionary.parentGuardians.addDialog.title')"
    :description="t('dictionary.parentGuardians.addDialog.description')"
    :dismissible="!submitting"
    :close="!submitting"
    :ui="{
      content: 'sm:max-w-3xl',
      description: 'mt-0.5 text-muted text-sm'
    }"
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
        <UTabs
          v-model="mode"
          :items="modeItems"
          :content="false"
          size="sm"
          :disabled="submitting"
        />

        <UFormField
          :label="t('dictionary.parentGuardians.addDialog.relation')"
          name="relationId"
          required
        >
          <USelect
            v-model="state.relationId"
            :items="relationItems"
            :placeholder="t('dictionary.parentGuardians.addDialog.relationPlaceholder')"
            class="w-full"
          />
        </UFormField>

        <template v-if="mode === 'existing'">
          <UFormField
            :label="t('dictionary.parentGuardians.addDialog.existingGuardian')"
            name="existingGuardianId"
            required
          >
            <ParentGuardianPicker
              v-model="selectedGuardianId"
              :excluded-ids="excludedGuardianIds"
              :disabled="submitting"
            />
          </UFormField>

          <ParentGuardianLinkedStudents
            v-if="selectedGuardianId"
            :guardian-id="selectedGuardianId"
          />
        </template>

        <ParentGuardianProfileFields
          v-else
          v-model:state="state"
          :contact-types="contactTypes"
          :disabled="submitting"
        />
      </UForm>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.parentGuardians.addDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('dictionary.parentGuardians.addDialog.submit')"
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

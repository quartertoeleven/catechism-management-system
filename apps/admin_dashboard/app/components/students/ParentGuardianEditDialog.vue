<script setup lang="ts">
import ParentGuardianProfileFields from '~/components/students/ParentGuardianProfileFields.vue'
import { updateParentGuardianProfile } from '~/generated-client'
import type {
  ParentGuardianFormState,
  ParentGuardianProfile,
  StudentContactTypeOption
} from '~/types/student-profile'
import { contactEntryToPayload } from '~/utils/student-contact-form'
import {
  createParentGuardianSchema,
  parentGuardianFromResponse,
  parentGuardianLabel
} from '~/utils/parent-guardian'

const props = defineProps<{
  guardian: ParentGuardianProfile | null
  contactTypes: StudentContactTypeOption[]
}>()

const emit = defineEmits<{
  updated: [guardian: ParentGuardianProfile]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const UNPROCESSABLE_STATUS = 422

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)

function createInitialState(): ParentGuardianFormState {
  return {
    fullName: '',
    saintName: '',
    job: '',
    note: '',
    contacts: []
  }
}

const state = reactive<ParentGuardianFormState>(createInitialState())

const schema = computed(() => createParentGuardianSchema(
  t,
  () => props.contactTypes
))

const canSubmit = computed(() => !submitting.value && props.guardian !== null)

const guardianLabel = computed(() => {
  const guardian = props.guardian
  if (!guardian) {
    return ''
  }
  return parentGuardianLabel(guardian)
})

watch(
  () => [open.value, props.guardian] as const,
  ([isOpen, guardian]) => {
    if (!isOpen || !guardian) {
      return
    }
    Object.assign(state, {
      fullName: guardian.fullName,
      saintName: guardian.saintName,
      job: guardian.job,
      note: guardian.note,
      contacts: guardian.contacts.map(contact => ({ ...contact }))
    })
  },
  { immediate: true }
)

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

async function onSubmit(): Promise<void> {
  const guardian = props.guardian
  if (submitting.value || !guardian) {
    return
  }

  submitting.value = true
  try {
    const result = await updateParentGuardianProfile({
      path: { parent_guardian_id: guardian.id },
      body: {
        full_name: state.fullName.trim(),
        saint_name: state.saintName.trim() || null,
        job: state.job.trim() || null,
        note: state.note.trim() || null,
        contacts: state.contacts.map(contactEntryToPayload)
      }
    })

    const updated = parentGuardianFromResponse(result)
    toast.add({
      title: t('dictionary.parentGuardians.editDialog.successTitle'),
      description: t('dictionary.parentGuardians.editDialog.success', {
        name: parentGuardianLabel(updated)
      }),
      color: 'success'
    })

    open.value = false
    emit('updated', updated)
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('dictionary.parentGuardians.editDialog.notFound'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('dictionary.parentGuardians.editDialog.error'),
      description: status === UNPROCESSABLE_STATUS
        ? t('dictionary.parentGuardians.editDialog.invalid')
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
    :title="t('dictionary.parentGuardians.editDialog.title')"
    :description="t('dictionary.parentGuardians.editDialog.description', {
      name: guardianLabel
    })"
    :dismissible="!submitting"
    :close="!submitting"
    :ui="{ content: 'sm:max-w-3xl' }"
  >
    <template #body>
      <div class="space-y-4">
        <UAlert
          color="warning"
          variant="subtle"
          icon="i-lucide-triangle-alert"
          :title="t('dictionary.parentGuardians.editDialog.sharedWarningTitle')"
          :description="t('dictionary.parentGuardians.editDialog.sharedWarningDescription')"
        />

        <UForm
          ref="formRef"
          :schema="schema"
          :state="state"
          :disabled="submitting"
          class="space-y-4"
          @submit="onSubmit"
        >
          <ParentGuardianProfileFields
            v-model:state="state"
            :contact-types="contactTypes"
            :disabled="submitting"
          />
        </UForm>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.parentGuardians.editDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('dictionary.parentGuardians.editDialog.save')"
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

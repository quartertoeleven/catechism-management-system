<script setup lang="ts">
import {
  changeStudentParentGuardianRelation,
  type StudentProfileResponse
} from '~/generated-client'
import type {
  ParentGuardianLink,
  ParentGuardianRelation
} from '~/types/student-profile'
import { parentGuardianLabel } from '~/utils/parent-guardian'

const props = defineProps<{
  studentCode: string
  link: ParentGuardianLink | null
  relations: ParentGuardianRelation[]
}>()

const emit = defineEmits<{
  updated: [profile: StudentProfileResponse]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404

const submitting = ref(false)
const relationId = ref('')

const relationItems = computed(() => props.relations.map(relation => ({
  label: relation.name,
  value: relation.id
})))

const guardianLabel = computed(() => props.link
  ? parentGuardianLabel(props.link.parentGuardian)
  : '')

const canSubmit = computed(() => (
  !submitting.value
  && props.link !== null
  && relationId.value.length > 0
))

watch(
  () => [open.value, props.link] as const,
  ([isOpen, link]) => {
    if (!isOpen || !link) {
      return
    }
    relationId.value = link.relation.id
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
  const link = props.link
  if (!canSubmit.value || !link) {
    return
  }

  submitting.value = true
  try {
    const result = await changeStudentParentGuardianRelation({
      path: {
        student_code: props.studentCode,
        link_id: link.id
      },
      body: {
        relation_id: relationId.value
      }
    })

    toast.add({
      title: t('dictionary.parentGuardians.changeRelationDialog.successTitle'),
      description: t(
        'dictionary.parentGuardians.changeRelationDialog.success',
        { name: guardianLabel.value }
      ),
      color: 'success'
    })

    open.value = false
    emit('updated', result)
  } catch (error) {
    if (errorStatus(error) === NOT_FOUND_STATUS) {
      toast.add({
        title: t('dictionary.parentGuardians.changeRelationDialog.notFound'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('dictionary.parentGuardians.changeRelationDialog.error'),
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
    :title="t('dictionary.parentGuardians.changeRelationDialog.title')"
    :description="t('dictionary.parentGuardians.changeRelationDialog.description', {
      name: guardianLabel
    })"
    :dismissible="!submitting"
    :close="!submitting"
  >
    <template #body>
      <UFormField
        :label="t('dictionary.parentGuardians.changeRelationDialog.relation')"
        required
      >
        <USelect
          v-model="relationId"
          :items="relationItems"
          :placeholder="t('dictionary.parentGuardians.changeRelationDialog.relationPlaceholder')"
          :disabled="submitting"
          class="w-full"
        />
      </UFormField>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.parentGuardians.changeRelationDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('dictionary.parentGuardians.changeRelationDialog.save')"
          color="primary"
          variant="solid"
          :loading="submitting"
          :disabled="!canSubmit"
          @click="onSubmit"
        />
      </div>
    </template>
  </UModal>
</template>

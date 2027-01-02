<script setup lang="ts">
import {
  listParentGuardianStudents,
  type StudentResponse
} from '~/generated-client'

const props = defineProps<{
  guardianId: string
}>()

const { t } = useI18n()

type LoadStatus = 'pending' | 'success' | 'error'

const items = ref<StudentResponse[]>([])
const status = ref<LoadStatus>('pending')

let requestId = 0

function studentLabel(student: StudentResponse): string {
  const saintName = student.saint_name?.trim() ?? ''
  return [saintName, student.full_name.trim()].filter(Boolean).join(' ')
}

async function load(): Promise<void> {
  const currentRequestId = ++requestId
  status.value = 'pending'
  items.value = []

  try {
    const result = await listParentGuardianStudents({
      path: { parent_guardian_id: props.guardianId }
    })
    if (currentRequestId !== requestId) {
      return
    }
    items.value = result.items
    status.value = 'success'
  } catch {
    if (currentRequestId !== requestId) {
      return
    }
    items.value = []
    status.value = 'error'
  }
}

watch(
  () => props.guardianId,
  () => {
    void load()
  },
  { immediate: true }
)

onScopeDispose(() => {
  requestId += 1
})
</script>

<template>
  <div class="space-y-2">
    <span class="text-sm font-medium text-highlighted">
      {{ t('dictionary.parentGuardians.addDialog.linkedStudents') }}
    </span>

    <div
      v-if="status === 'pending'"
      class="space-y-2 rounded-lg border border-default p-3"
    >
      <USkeleton class="h-5 w-1/2" />
      <USkeleton class="h-4 w-1/3" />
    </div>

    <div
      v-else-if="status === 'error'"
      class="flex items-center justify-between gap-2 rounded-lg border border-default p-3"
    >
      <span class="text-sm text-error">
        {{ t('dictionary.parentGuardians.addDialog.linkedStudentsLoadError') }}
      </span>
      <UButton
        :label="t('dictionary.parentGuardians.addDialog.retry')"
        color="neutral"
        variant="subtle"
        size="xs"
        @click="load"
      />
    </div>

    <div
      v-else-if="items.length === 0"
      class="rounded-lg border border-dashed border-default p-3 text-sm text-muted"
    >
      {{ t('dictionary.parentGuardians.addDialog.linkedStudentsEmpty') }}
    </div>

    <ul
      v-else
      class="divide-y divide-default rounded-lg border border-default"
    >
      <li
        v-for="student in items"
        :key="student.id"
        class="flex flex-wrap items-center justify-between gap-2 px-3 py-2"
      >
        <div class="min-w-0">
          <p class="text-sm font-medium break-words text-highlighted">
            {{ studentLabel(student) }}
          </p>
          <p class="font-mono text-xs text-muted">
            {{ student.code }}
          </p>
        </div>
        <UBadge
          v-if="!student.is_active"
          color="neutral"
          variant="subtle"
          size="sm"
        >
          {{ t('dictionary.students.status.inactive') }}
        </UBadge>
      </li>
    </ul>
  </div>
</template>

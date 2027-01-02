<script setup lang="ts">
import { studentInitials } from '~/utils/student'

const props = defineProps<{
  code: string
  fullName: string
  saintName: string
  isActive: boolean
}>()

const { t } = useI18n()

const initials = computed(() => studentInitials(props.fullName))

const saintNameLabel = computed(() => props.saintName.trim())
</script>

<template>
  <UCard
    variant="soft"
    :ui="{ root: 'bg-transparent' }"
  >
    <div class="flex flex-col items-center gap-4 text-center">
      <UAvatar
        :text="initials"
        size="3xl"
        class="size-32 shrink-0 text-4xl"
      />

      <div class="min-w-0 space-y-1">
        <p
          v-if="saintNameLabel"
          class="text-sm font-medium break-words text-muted"
        >
          {{ saintNameLabel }}
        </p>
        <h2 class="text-xl font-semibold break-words text-highlighted">
          {{ fullName }}
        </h2>
        <div class="flex flex-col items-center gap-1 text-sm text-muted">
          <span class="font-mono">{{ code }}</span>
          <UBadge
            :color="isActive ? 'success' : 'error'"
            variant="subtle"
            size="sm"
          >
            {{
              isActive
                ? t('dictionary.students.status.active')
                : t('dictionary.students.status.inactive')
            }}
          </UBadge>
        </div>
      </div>
    </div>
  </UCard>
</template>

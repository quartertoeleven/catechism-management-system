<script setup lang="ts">
import type { DropdownMenuItem } from '@nuxt/ui'
import {
  listStudyYears,
  type StudyYearResponse
} from '~/generated-client'

defineProps<{
  collapsed?: boolean
}>()

const { t } = useI18n()
const {
  selectedCode,
  isInitialized,
  setSelectedCode,
  notifySelectionChanged
} = useSelectedStudyYear()

const { data: studyYearsData, status } = useAsyncData(
  'study-years',
  () => listStudyYears({}),
  { default: () => ({ items: [] }) }
)

const studyYears = computed(() => studyYearsData.value?.items ?? [])
const isLoading = computed(() => status.value === 'pending')
const hasError = computed(() => status.value === 'error')

const selectedStudyYear = computed(() => {
  const code = selectedCode.value
  if (!code) {
    return null
  }
  return studyYears.value.find(year => year.code === code) ?? null
})

const triggerName = computed(() => {
  if (selectedStudyYear.value) {
    return selectedStudyYear.value.name
  }
  if (isLoading.value) {
    return t('studyYearPicker.loading')
  }
  if (selectedCode.value) {
    return selectedCode.value
  }
  if (hasError.value) {
    return t('studyYearPicker.error')
  }
  return t('studyYearPicker.empty')
})

const tooltipText = computed(() => selectedStudyYear.value?.name ?? '')

const initialized = ref(false)

function resolveInitialSelection(years: StudyYearResponse[]): void {
  const storedCode = selectedCode.value
  if (storedCode && years.some(year => year.code === storedCode)) {
    return
  }

  const currentStudyYear = years.find(year => year.is_current)
  setSelectedCode(currentStudyYear?.code ?? null)
}

watch(
  [studyYearsData, status],
  ([data, currentStatus]) => {
    if (currentStatus !== 'success' && currentStatus !== 'error') {
      return
    }
    if (currentStatus === 'success') {
      resolveInitialSelection(data?.items ?? [])
    }
    if (!initialized.value) {
      initialized.value = true
      isInitialized.value = true
    }
  },
  { immediate: true }
)

function onSelectStudyYear(code: string): void {
  if (code === selectedCode.value) {
    return
  }
  setSelectedCode(code)
  notifySelectionChanged()
}

interface StudyYearMenuItem extends DropdownMenuItem {
  year: StudyYearResponse
}

function itemYear(item: unknown): StudyYearResponse {
  return (item as StudyYearMenuItem).year
}

const items = computed<DropdownMenuItem[][]>(() => [
  studyYears.value.map((year): StudyYearMenuItem => ({
    label: year.name,
    description: year.code,
    type: 'checkbox',
    checked: year.code === selectedCode.value,
    slot: 'study-year',
    year,
    onSelect: () => onSelectStudyYear(year.code)
  }))
])
</script>

<template>
  <UDropdownMenu
    :items="items"
    :disabled="!studyYears.length"
    :content="{ align: 'center', collisionPadding: 12 }"
    :ui="{ content: collapsed ? 'w-56' : 'w-(--reka-dropdown-menu-trigger-width)' }"
  >
    <template #default="{ open }">
      <UTooltip
        :text="tooltipText"
        :disabled="!tooltipText || open"
        :content="{ side: 'right', align: 'center' }"
      >
        <UButton
          color="neutral"
          variant="ghost"
          block
          :square="collapsed"
          class="data-[state=open]:bg-elevated"
          :class="[!collapsed && 'py-2']"
          :aria-label="t('studyYearPicker.label')"
          :ui="{
            base: 'justify-start',
            trailingIcon: 'text-dimmed'
          }"
        >
          <template #leading>
            <UIcon name="i-lucide-calendar-range" class="size-5 shrink-0" />
          </template>

          <span
            v-if="!collapsed"
            class="flex min-w-0 flex-1 items-center"
          >
            <span class="max-w-full truncate text-left">
              {{ triggerName }}
            </span>
          </span>

          <template v-if="!collapsed" #trailing>
            <UIcon
              name="i-lucide-chevrons-up-down"
              class="size-4 shrink-0 text-dimmed"
            />
          </template>
        </UButton>
      </UTooltip>
    </template>

    <template #study-year-description="{ item }">
      <span class="flex min-w-0 items-center gap-2">
        <span class="truncate">
          {{ itemYear(item).code }}
        </span>
        <UBadge
          v-if="itemYear(item).is_current"
          color="primary"
          variant="subtle"
          size="sm"
          class="shrink-0"
        >
          {{ t('studyYearPicker.current') }}
        </UBadge>
        <UBadge
          v-if="itemYear(item).is_readonly"
          color="warning"
          variant="subtle"
          size="sm"
          class="shrink-0"
        >
          {{ t('studyYears.status.readonly') }}
        </UBadge>
        <UBadge
          v-if="!itemYear(item).is_active"
          color="neutral"
          variant="subtle"
          size="sm"
          class="shrink-0"
        >
          {{ t('studyYears.status.inactive') }}
        </UBadge>
      </span>
    </template>
  </UDropdownMenu>
</template>

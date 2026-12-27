<script setup lang="ts">
import type { TableColumn } from '@nuxt/ui'
import {
  getGroupedRowModel,
  type ExpandedState,
  type GroupingOptions
} from '@tanstack/table-core'
import {
  listGeneralSchedules,
  type GeneralScheduleResponse,
  type StudyYearResponse
} from '~/generated-client'
import {
  formatScheduleDate,
  formatScheduleTime,
  formatScheduleWeekday,
  scheduleColorValue,
  scheduleDateKey,
  scheduleWeekdayIndex
} from '~/utils/general-schedule'

definePageMeta({
  alias: '/general-schedule'
})

const SUNDAY_INDEX = 0
const MONTH_KEY_LENGTH = 7

interface GeneralSchedulePageData {
  studyYear: StudyYearResponse | null
  items: GeneralScheduleResponse[]
}

interface GeneralScheduleTime {
  startTime: string
  startDate: string
  endTime: string | null
  endDate: string | null
}

interface GeneralScheduleActivity {
  id: string
  time: GeneralScheduleTime
  activityTypeName: string
  name: string
  color: string | undefined
  source: GeneralScheduleResponse
}

interface GeneralScheduleRow {
  id: string
  monthKey: string
  monthLabel: string
  dateLabel: string
  weekdayLabel: string
  activities: GeneralScheduleActivity[]
}

const { t } = useI18n()
const { selectedCode, isInitialized } = useSelectedStudyYear()

const UButton = resolveComponent('UButton')
const UTooltip = resolveComponent('UTooltip')

const currentMonthKey = scheduleDateKey(new Date().toISOString()).slice(0, 7)

const expanded = ref<ExpandedState>({
  [`monthKey:${currentMonthKey}`]: true
})

const formOpen = ref(false)
const selectedSchedule = ref<GeneralScheduleResponse | null>(null)
const deleteDialogOpen = ref(false)
const deleteTarget = ref<GeneralScheduleResponse | null>(null)

function openCreate(): void {
  selectedSchedule.value = null
  formOpen.value = true
}

function openEdit(schedule: GeneralScheduleResponse): void {
  selectedSchedule.value = schedule
  formOpen.value = true
}

function openDelete(schedule: GeneralScheduleResponse): void {
  deleteTarget.value = schedule
  deleteDialogOpen.value = true
}

function onScheduleDeleted(): void {
  void load()
}

function expandMonthOf(startAt: string): void {
  const monthKey = scheduleDateKey(startAt).slice(0, MONTH_KEY_LENGTH)
  const current = expanded.value
  expanded.value = {
    ...(typeof current === 'object' && current !== null ? current : {}),
    [`monthKey:${monthKey}`]: true
  }
}

function onScheduleSaved(startAt: string): void {
  expandMonthOf(startAt)
  void load()
}

const data = ref<GeneralSchedulePageData>({ studyYear: null, items: [] })
const status = ref<'idle' | 'pending' | 'success' | 'error'>('idle')
const error = ref<Error | null>(null)

const searchQuery = ref('')
const selectedActivityTypeId = ref<string | null>(null)

const activityTypeFilterItems = computed(() => {
  const types = new Map<string, {
    label: string
    value: string
    color: string | undefined
  }>()

  for (const item of data.value.items) {
    if (!types.has(item.schedule_activity_type_id)) {
      types.set(item.schedule_activity_type_id, {
        label: item.schedule_activity_type_name,
        value: item.schedule_activity_type_id,
        color: scheduleColorValue(item.schedule_activity_type_color)
      })
    }
  }

  return [...types.values()]
})

const filteredItems = computed(() => {
  const query = searchQuery.value.trim().toLocaleLowerCase()
  const activityTypeId = selectedActivityTypeId.value

  return data.value.items.filter((item) => {
    if (activityTypeId && item.schedule_activity_type_id !== activityTypeId) {
      return false
    }
    if (query && !item.name.toLocaleLowerCase().includes(query)) {
      return false
    }
    return true
  })
})

let loadRequestId = 0

async function load(): Promise<void> {
  const requestId = ++loadRequestId

  if (!isInitialized.value || !selectedCode.value) {
    data.value = { studyYear: null, items: [] }
    status.value = 'idle'
    error.value = null
    return
  }

  status.value = 'pending'
  error.value = null

  try {
    const result = await listGeneralSchedules({
      path: { study_year_code: selectedCode.value }
    })
    if (requestId !== loadRequestId) {
      return
    }
    data.value = {
      studyYear: result.study_year,
      items: result.items
    }
    status.value = 'success'
  } catch (err) {
    if (requestId !== loadRequestId) {
      return
    }
    error.value = err instanceof Error ? err : new Error(String(err))
    status.value = 'error'
  }
}

watch([isInitialized, selectedCode], () => {
  searchQuery.value = ''
  selectedActivityTypeId.value = null
  void load()
}, { immediate: true })

const isAwaitingSelection = computed(() => !isInitialized.value)

const rows = computed<GeneralScheduleRow[]>(() => {
  const groups = new Map<string, GeneralScheduleRow>()

  for (const item of filteredItems.value) {
    const dateKey = scheduleDateKey(item.start_at)
    const activity: GeneralScheduleActivity = {
      id: item.id,
      time: {
        startTime: formatScheduleTime(item.start_at),
        startDate: formatScheduleDate(item.start_at),
        endTime: item.end_at === null ? null : formatScheduleTime(item.end_at),
        endDate: item.end_at === null ? null : formatScheduleDate(item.end_at)
      },
      activityTypeName: item.schedule_activity_type_name,
      name: item.name,
      color: scheduleColorValue(item.schedule_activity_type_color),
      source: item
    }

    const group = groups.get(dateKey)
    if (group) {
      group.activities.push(activity)
    } else {
      const [year, month] = dateKey.split('-')
      groups.set(dateKey, {
        id: dateKey,
        monthKey: dateKey.slice(0, MONTH_KEY_LENGTH),
        monthLabel: t('generalSchedules.monthLabel', {
          month: Number(month),
          year
        }),
        dateLabel: formatScheduleDate(item.start_at),
        weekdayLabel: scheduleWeekdayIndex(item.start_at) === SUNDAY_INDEX
          ? t('generalSchedules.weekdays.sunday')
          : formatScheduleWeekday(item.start_at),
        activities: [activity]
      })
    }
  }

  return [...groups.values()]
})

function renderActivityTime(activity: GeneralScheduleActivity) {
  const { startTime, startDate, endTime, endDate } = activity.time

  if (endTime === null || endDate === null) {
    return h(
      'div',
      { class: 'flex h-5 items-center text-muted' },
      t('generalSchedules.timeFrom', { time: startTime })
    )
  }

  if (endDate === startDate) {
    return h('div', { class: 'flex h-5 items-center gap-1.5 text-muted' }, [
      h('span', startTime),
      h('span', { class: 'text-dimmed' }, t('generalSchedules.separator')),
      h('span', endTime)
    ])
  }

  return h('div', { class: 'flex items-center gap-2 py-0.5 text-muted' }, [
    h('div', { class: 'flex flex-col leading-tight' }, [
      h('span', startTime),
      h('span', { class: 'text-xs' }, startDate)
    ]),
    h('span', { class: 'text-dimmed' }, t('generalSchedules.separator')),
    h('div', { class: 'flex flex-col leading-tight' }, [
      h('span', endTime),
      h('span', { class: 'text-xs' }, endDate)
    ])
  ])
}

function withTooltip(
  text: string,
  button: ReturnType<typeof h>
): ReturnType<typeof h> {
  return h(UTooltip, { text }, { default: () => button })
}

function renderActivityActions(activity: GeneralScheduleActivity) {
  return h('div', { class: 'flex h-5 items-center justify-end gap-1' }, [
    withTooltip(
      t('generalSchedules.actions.edit'),
      h(UButton, {
        'icon': 'i-lucide-pencil',
        'color': 'neutral',
        'variant': 'ghost',
        'size': 'xs',
        'aria-label': t('generalSchedules.actions.edit'),
        'onClick': () => openEdit(activity.source)
      })
    ),
    withTooltip(
      t('generalSchedules.actions.delete'),
      h(UButton, {
        'icon': 'i-lucide-trash',
        'color': 'error',
        'variant': 'ghost',
        'size': 'xs',
        'aria-label': t('generalSchedules.actions.delete'),
        'onClick': () => openDelete(activity.source)
      })
    )
  ])
}

const grouping = ref(['monthKey'])

const groupingOptions = ref<GroupingOptions>({
  groupedColumnMode: 'remove',
  getGroupedRowModel: getGroupedRowModel()
})

const columns: TableColumn<GeneralScheduleRow>[] = [
  {
    id: 'group',
    header: t('generalSchedules.columns.month'),
    meta: {
      class: {
        th: 'w-40',
        td: 'w-40'
      }
    }
  },
  {
    accessorKey: 'monthKey',
    header: ''
  },
  {
    id: 'date',
    header: t('generalSchedules.columns.date'),
    cell: ({ row }) => row.getIsGrouped()
      ? null
      : h('div', { class: 'space-y-0.5' }, [
          h('div', { class: 'flex h-5 items-center font-medium text-highlighted' }, row.original.dateLabel),
          h('div', { class: 'flex h-5 items-center text-sm text-muted' }, row.original.weekdayLabel)
        ])
  },
  {
    id: 'time',
    header: t('generalSchedules.columns.time'),
    cell: ({ row }) => row.getIsGrouped()
      ? null
      : h(
          'div',
          { class: 'space-y-0.5' },
          row.original.activities.map(renderActivityTime)
        )
  },
  {
    id: 'activity',
    header: t('generalSchedules.columns.activity'),
    cell: ({ row }) => row.getIsGrouped()
      ? null
      : h(
          'div',
          { class: 'space-y-0.5' },
          row.original.activities.map(activity => h(
            'div',
            { class: 'flex h-5 min-w-0 items-center gap-2' },
            [
              h('span', {
                class: 'size-3 shrink-0 rounded-full border border-default',
                style: { backgroundColor: activity.color }
              }),
              h('div', { class: 'flex min-w-0 items-center gap-1.5' }, [
                h('span', { class: 'shrink-0' }, activity.activityTypeName),
                h('span', { class: 'shrink-0 text-dimmed' }, t('generalSchedules.separator')),
                h('span', { class: 'truncate' }, activity.name)
              ])
            ]
          ))
        )
  },
  {
    id: 'actions',
    header: '',
    meta: {
      class: {
        th: 'w-24',
        td: 'w-24'
      }
    },
    cell: ({ row }) => row.getIsGrouped()
      ? null
      : h(
          'div',
          { class: 'space-y-0.5' },
          row.original.activities.map(renderActivityActions)
        )
  }
]
</script>

<template>
  <UDashboardPanel id="general-schedules">
    <template #header>
      <UDashboardNavbar :title="t('generalSchedules.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <GeneralScheduleFormDialog
            v-if="data?.studyYear"
            v-model:open="formOpen"
            :study-year-code="data.studyYear.code"
            :schedule="selectedSchedule"
            @saved="onScheduleSaved"
          />
          <GeneralScheduleDeleteDialog
            v-if="data?.studyYear"
            v-model:open="deleteDialogOpen"
            :study-year-code="data.studyYear.code"
            :schedule="deleteTarget"
            @deleted="onScheduleDeleted"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <UAlert
        v-if="error"
        color="error"
        variant="subtle"
        :title="t('generalSchedules.error')"
        :description="error.message"
        class="mb-4"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('generalSchedules.retry')"
            @click="load()"
          />
        </template>
      </UAlert>

      <UAlert
        v-else-if="!isAwaitingSelection && status === 'success' && !data?.studyYear"
        color="warning"
        variant="subtle"
        :title="t('generalSchedules.noCurrentStudyYear')"
      />

      <div
        v-if="data?.studyYear && status === 'success'"
        class="flex flex-wrap items-center gap-3"
      >
        <div class="flex min-w-0 flex-1 flex-wrap items-center gap-2">
          <UInput
            v-model="searchQuery"
            icon="i-lucide-search"
            :placeholder="t('generalSchedules.filters.namePlaceholder')"
            :aria-label="t('generalSchedules.filters.nameLabel')"
            class="min-w-0 flex-1"
          />
          <USelectMenu
            v-model="selectedActivityTypeId"
            :items="activityTypeFilterItems"
            value-key="value"
            :placeholder="t('generalSchedules.filters.activityTypePlaceholder')"
            :clear="true"
            :aria-label="t('generalSchedules.filters.activityTypeLabel')"
            class="w-full shrink-0 sm:w-56"
          >
            <template #item-label="{ item }">
              <div class="flex items-center gap-2">
                <span
                  class="block size-2 shrink-0 rounded-full border border-default"
                  :style="{ backgroundColor: item.color }"
                />
                <span class="truncate">{{ item.label }}</span>
              </div>
            </template>
          </USelectMenu>
        </div>
        <div class="flex shrink-0 items-center">
          <UButton
            :label="t('generalSchedules.add')"
            icon="i-lucide-plus"
            @click="openCreate"
          />
        </div>
      </div>

      <div
        v-if="isAwaitingSelection || status === 'pending'"
        class="space-y-2"
        :aria-label="t('generalSchedules.loading')"
      >
        <div class="grid grid-cols-5 gap-4 px-3 py-2">
          <USkeleton
            v-for="column in 5"
            :key="`header-${column}`"
            class="h-4 w-full"
          />
        </div>
        <div
          v-for="row in 10"
          :key="`row-${row}`"
          class="grid grid-cols-5 gap-4 border-t border-default px-3 py-2"
        >
          <USkeleton
            v-for="column in 5"
            :key="`cell-${row}-${column}`"
            class="h-7 w-full"
          />
        </div>
      </div>

      <UTable
        v-else-if="data?.studyYear"
        v-model:expanded="expanded"
        :grouping="grouping"
        :grouping-options="groupingOptions"
        :expanded-options="{ autoResetExpanded: false }"
        class="shrink-0"
        :data="rows"
        :columns="columns"
        :empty="t('generalSchedules.empty')"
        :ui="{
          base: 'table-fixed border-separate border-spacing-0',
          thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
          tbody: '[&>tr]:last:[&>td]:border-b-0 [&>tr:has(>td[colspan])]:hidden',
          th: 'px-3 py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
          td: 'px-3 py-2 border-b border-default',
          separator: 'h-0'
        }"
      >
        <template #group-cell="{ row }">
          <div v-if="row.getIsGrouped()" class="flex items-center gap-2">
            <UButton
              color="neutral"
              variant="outline"
              size="xs"
              :icon="row.getIsExpanded() ? 'i-lucide-minus' : 'i-lucide-plus'"
              :aria-label="row.getIsExpanded() ? t('generalSchedules.collapseMonth') : t('generalSchedules.expandMonth')"
              @click="row.toggleExpanded()"
            />
            <span class="font-semibold text-highlighted">{{ row.original.monthLabel }}</span>
          </div>
        </template>
      </UTable>

      <div
        v-if="data?.studyYear && status !== 'pending'"
        class="mt-auto flex items-center gap-3 border-t border-default pt-4"
      >
        <div class="text-sm text-muted">
          {{ t('common.total', { count: rows.length }) }}
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>

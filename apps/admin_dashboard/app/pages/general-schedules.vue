<script setup lang="ts">
import type { TableColumn } from '@nuxt/ui'
import {
  getGroupedRowModel,
  type ExpandedState,
  type GroupingOptions
} from '@tanstack/table-core'
import {
  listGeneralSchedules,
  listStudyYears,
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

const SUNDAY_INDEX = 0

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

const currentMonthKey = scheduleDateKey(new Date().toISOString()).slice(0, 7)

const expanded = ref<ExpandedState>({
  [`monthKey:${currentMonthKey}`]: true
})

const { data, status, error, refresh } = useAsyncData<GeneralSchedulePageData>(
  'general-schedules',
  async () => {
    const studyYears = await listStudyYears({})
    const currentStudyYear = studyYears.items.find(year => year.is_current)
    if (!currentStudyYear) {
      return { studyYear: null, items: [] }
    }

    const result = await listGeneralSchedules({
      path: { study_year_code: currentStudyYear.code }
    })
    return {
      studyYear: result.study_year,
      items: result.items
    }
  },
  {
    default: () => ({ studyYear: null, items: [] })
  }
)

const rows = computed<GeneralScheduleRow[]>(() => {
  const groups = new Map<string, GeneralScheduleRow>()

  for (const item of data.value?.items ?? []) {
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
      color: scheduleColorValue(item.schedule_activity_type_color)
    }

    const group = groups.get(dateKey)
    if (group) {
      group.activities.push(activity)
    } else {
      const [year, month] = dateKey.split('-')
      groups.set(dateKey, {
        id: dateKey,
        monthKey: dateKey.slice(0, 7),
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
          <UBadge
            v-if="data?.studyYear"
            color="neutral"
            variant="subtle"
          >
            {{ data.studyYear.code }} - {{ data.studyYear.name }}
          </UBadge>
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
            @click="refresh()"
          />
        </template>
      </UAlert>

      <UAlert
        v-else-if="status === 'success' && !data?.studyYear"
        color="warning"
        variant="subtle"
        :title="t('generalSchedules.noCurrentStudyYear')"
      />

      <div
        v-if="status === 'pending'"
        class="space-y-2"
        :aria-label="t('generalSchedules.loading')"
      >
        <div class="grid grid-cols-4 gap-4 px-3 py-2">
          <USkeleton
            v-for="column in 4"
            :key="`header-${column}`"
            class="h-4 w-full"
          />
        </div>
        <div
          v-for="row in 10"
          :key="`row-${row}`"
          class="grid grid-cols-4 gap-4 border-t border-default px-3 py-2"
        >
          <USkeleton
            v-for="column in 4"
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

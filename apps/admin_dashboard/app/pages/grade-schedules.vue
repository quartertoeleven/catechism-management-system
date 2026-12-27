<script setup lang="ts">
import type { DropdownMenuItem, TableColumn } from '@nuxt/ui'
import {
  getGroupedRowModel,
  type ExpandedState,
  type GroupingOptions
} from '@tanstack/table-core'
import {
  listGradeSchedules,
  listGrades,
  type GradeResponse,
  type GradeScheduleResponse,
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
const MONTH_KEY_LENGTH = 7

interface GradesPageData {
  studyYear: StudyYearResponse | null
  items: GradeResponse[]
}

interface GradeScheduleTime {
  startTime: string
  startDate: string
  endTime: string | null
  endDate: string | null
}

interface GradeScheduleActivity {
  id: string
  time: GradeScheduleTime
  activityTypeName: string
  name: string
  color: string | undefined
  source: GradeScheduleResponse
}

interface GradeScheduleRow {
  id: string
  monthKey: string
  monthLabel: string
  dateLabel: string
  weekdayLabel: string
  activities: GradeScheduleActivity[]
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
const selectedSchedule = ref<GradeScheduleResponse | null>(null)
const deleteDialogOpen = ref(false)
const deleteTarget = ref<GradeScheduleResponse | null>(null)
const syncDialogOpen = ref(false)
const bulkTimeDialogOpen = ref(false)

const splitMenuItems = computed<DropdownMenuItem[]>(() => [
  {
    label: t('gradeSchedules.sync.menuItem'),
    icon: 'i-lucide-refresh-cw',
    onSelect() {
      syncDialogOpen.value = true
    }
  },
  {
    label: t('gradeSchedules.bulkTime.menuItem'),
    icon: 'i-lucide-clock',
    onSelect() {
      bulkTimeDialogOpen.value = true
    }
  }
])

const gradesData = ref<GradesPageData>({ studyYear: null, items: [] })
const gradesStatus = ref<'idle' | 'pending' | 'success' | 'error'>('idle')
const gradesError = ref<Error | null>(null)
const selectedGradeId = ref<string | undefined>(undefined)

const selectedGrade = computed(() => gradesData.value.items
  .find(grade => grade.id === selectedGradeId.value) ?? null)

const scheduleItems = ref<GradeScheduleResponse[]>([])
const scheduleStatus = ref<'idle' | 'pending' | 'success' | 'error'>('idle')
const scheduleError = ref<Error | null>(null)

const searchQuery = ref('')
const selectedActivityTypeId = ref<string | null>(null)

const activityTypeFilterItems = computed(() => {
  const types = new Map<string, {
    label: string
    value: string
    color: string | undefined
  }>()

  for (const item of scheduleItems.value) {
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

const filteredScheduleItems = computed(() => {
  const query = searchQuery.value.trim().toLocaleLowerCase()
  const activityTypeId = selectedActivityTypeId.value

  return scheduleItems.value.filter((item) => {
    if (activityTypeId && item.schedule_activity_type_id !== activityTypeId) {
      return false
    }
    if (query && !item.name.toLocaleLowerCase().includes(query)) {
      return false
    }
    return true
  })
})

const gradeItems = computed(() => gradesData.value.items.map(grade => ({
  label: t('gradeSchedules.gradePicker.optionLabel', {
    name: grade.name,
    code: grade.code
  }),
  value: grade.id
})))

const canModify = computed(() => gradesData.value.studyYear != null
  && !gradesData.value.studyYear.is_readonly)

const isAwaitingSelection = computed(() => !isInitialized.value)
const isLoadingGrades = computed(
  () => isAwaitingSelection.value || gradesStatus.value === 'pending'
)

let gradesRequestId = 0
let schedulesRequestId = 0

function clearSchedules(): void {
  schedulesRequestId += 1
  scheduleItems.value = []
  scheduleStatus.value = 'idle'
  scheduleError.value = null
}

async function loadSchedules(): Promise<void> {
  const requestId = ++schedulesRequestId
  const grade = selectedGrade.value

  if (!isInitialized.value || !selectedCode.value || grade === null) {
    scheduleItems.value = []
    scheduleStatus.value = 'idle'
    scheduleError.value = null
    return
  }

  scheduleStatus.value = 'pending'
  scheduleError.value = null
  scheduleItems.value = []

  try {
    const result = await listGradeSchedules({
      path: {
        study_year_code: selectedCode.value,
        grade_id: grade.id
      }
    })
    if (requestId !== schedulesRequestId) {
      return
    }
    scheduleItems.value = result.items
    scheduleStatus.value = 'success'
  } catch (err) {
    if (requestId !== schedulesRequestId) {
      return
    }
    scheduleError.value = err instanceof Error ? err : new Error(String(err))
    scheduleStatus.value = 'error'
  }
}

async function loadGrades(): Promise<void> {
  const requestId = ++gradesRequestId

  if (!isInitialized.value || !selectedCode.value) {
    gradesData.value = { studyYear: null, items: [] }
    gradesStatus.value = 'idle'
    gradesError.value = null
    selectedGradeId.value = undefined
    clearSchedules()
    return
  }

  gradesStatus.value = 'pending'
  gradesError.value = null
  gradesData.value = { studyYear: null, items: [] }

  try {
    const result = await listGrades({
      path: { study_year_code: selectedCode.value }
    })
    if (requestId !== gradesRequestId) {
      return
    }
    gradesData.value = {
      studyYear: result.study_year,
      items: result.items
    }
    gradesStatus.value = 'success'
    if (selectedGradeId.value
      && !result.items.some(grade => grade.id === selectedGradeId.value)) {
      selectedGradeId.value = undefined
    }
  } catch (err) {
    if (requestId !== gradesRequestId) {
      return
    }
    gradesError.value = err instanceof Error ? err : new Error(String(err))
    gradesStatus.value = 'error'
  }
}

watch([isInitialized, selectedCode], () => {
  selectedGradeId.value = undefined
  clearSchedules()
  void loadGrades()
}, { immediate: true })

watch(selectedGrade, (grade) => {
  searchQuery.value = ''
  selectedActivityTypeId.value = null
  if (grade === null) {
    clearSchedules()
    return
  }
  void loadSchedules()
})

function onGradeSelect(value: string | undefined): void {
  selectedGradeId.value = value ?? undefined
  selectedSchedule.value = null
  deleteTarget.value = null
  formOpen.value = false
  deleteDialogOpen.value = false
  syncDialogOpen.value = false
  bulkTimeDialogOpen.value = false
}

function openCreate(): void {
  if (!selectedGrade.value) {
    return
  }
  selectedSchedule.value = null
  formOpen.value = true
}

function openEdit(schedule: GradeScheduleResponse): void {
  selectedSchedule.value = schedule
  formOpen.value = true
}

function openDelete(schedule: GradeScheduleResponse): void {
  deleteTarget.value = schedule
  deleteDialogOpen.value = true
}

function onScheduleDeleted(): void {
  void loadSchedules()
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
  void loadSchedules()
}

const rows = computed<GradeScheduleRow[]>(() => {
  const groups = new Map<string, GradeScheduleRow>()

  for (const item of filteredScheduleItems.value) {
    const dateKey = scheduleDateKey(item.start_at)
    const activity: GradeScheduleActivity = {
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
        monthLabel: t('gradeSchedules.monthLabel', {
          month: Number(month),
          year
        }),
        dateLabel: formatScheduleDate(item.start_at),
        weekdayLabel: scheduleWeekdayIndex(item.start_at) === SUNDAY_INDEX
          ? t('gradeSchedules.weekdays.sunday')
          : formatScheduleWeekday(item.start_at),
        activities: [activity]
      })
    }
  }

  return [...groups.values()]
})

function renderActivityTime(activity: GradeScheduleActivity) {
  const { startTime, startDate, endTime, endDate } = activity.time

  if (endTime === null || endDate === null) {
    return h(
      'div',
      { class: 'flex h-5 items-center text-muted' },
      t('gradeSchedules.timeFrom', { time: startTime })
    )
  }

  if (endDate === startDate) {
    return h('div', { class: 'flex h-5 items-center gap-1.5 text-muted' }, [
      h('span', startTime),
      h('span', { class: 'text-dimmed' }, t('gradeSchedules.separator')),
      h('span', endTime)
    ])
  }

  return h('div', { class: 'flex items-center gap-2 py-0.5 text-muted' }, [
    h('div', { class: 'flex flex-col leading-tight' }, [
      h('span', startTime),
      h('span', { class: 'text-xs' }, startDate)
    ]),
    h('span', { class: 'text-dimmed' }, t('gradeSchedules.separator')),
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

function renderActivityActions(activity: GradeScheduleActivity) {
  return h('div', { class: 'flex h-5 items-center justify-end gap-1' }, [
    withTooltip(
      t('gradeSchedules.actions.edit'),
      h(UButton, {
        'icon': 'i-lucide-pencil',
        'color': 'neutral',
        'variant': 'ghost',
        'size': 'xs',
        'aria-label': t('gradeSchedules.actions.edit'),
        'onClick': () => openEdit(activity.source)
      })
    ),
    withTooltip(
      t('gradeSchedules.actions.delete'),
      h(UButton, {
        'icon': 'i-lucide-trash',
        'color': 'error',
        'variant': 'ghost',
        'size': 'xs',
        'aria-label': t('gradeSchedules.actions.delete'),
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

const columns = computed<TableColumn<GradeScheduleRow>[]>(() => {
  const baseColumns: TableColumn<GradeScheduleRow>[] = [
    {
      id: 'group',
      header: t('gradeSchedules.columns.month'),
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
      header: t('gradeSchedules.columns.date'),
      cell: ({ row }) => row.getIsGrouped()
        ? null
        : h('div', { class: 'space-y-0.5' }, [
            h('div', { class: 'flex h-5 items-center font-medium text-highlighted' }, row.original.dateLabel),
            h('div', { class: 'flex h-5 items-center text-sm text-muted' }, row.original.weekdayLabel)
          ])
    },
    {
      id: 'time',
      header: t('gradeSchedules.columns.time'),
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
      header: t('gradeSchedules.columns.activity'),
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
                  h('span', { class: 'shrink-0 text-dimmed' }, t('gradeSchedules.separator')),
                  h('span', { class: 'truncate' }, activity.name)
                ])
              ]
            ))
          )
    }
  ]

  if (!canModify.value) {
    return baseColumns
  }

  return [
    ...baseColumns,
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
})

const skeletonColumnCount = computed(
  () => gradesData.value.studyYear && !canModify.value ? 4 : 5
)
</script>

<template>
  <UDashboardPanel id="grade-schedules">
    <template #header>
      <UDashboardNavbar :title="t('gradeSchedules.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <USelect
            v-if="gradesData.studyYear"
            :model-value="selectedGradeId"
            :items="gradeItems"
            :placeholder="t('gradeSchedules.gradePicker.placeholder')"
            :aria-label="t('gradeSchedules.gradePicker.label')"
            :loading="gradesStatus === 'pending'"
            :disabled="gradesStatus === 'pending' || gradeItems.length === 0"
            class="w-80"
            @update:model-value="onGradeSelect"
          >
            <template #default>
              <span
                v-if="selectedGrade"
                class="flex min-w-0 items-center gap-1.5"
              >
                <span class="shrink-0 font-semibold text-highlighted">
                  {{ t('gradeSchedules.gradePicker.selectedLabel') }}
                </span>
                <span class="truncate">
                  {{ t('gradeSchedules.gradePicker.optionLabel', {
                    name: selectedGrade.name,
                    code: selectedGrade.code
                  }) }}
                </span>
              </span>
              <span v-else class="text-dimmed">
                {{ t('gradeSchedules.gradePicker.placeholder') }}
              </span>
            </template>
          </USelect>
          <GradeScheduleFormDialog
            v-if="gradesData.studyYear && selectedGrade"
            v-model:open="formOpen"
            :study-year-code="gradesData.studyYear.code"
            :grade-id="selectedGrade.id"
            :schedule="selectedSchedule"
            @saved="onScheduleSaved"
          />
          <GradeScheduleSyncDialog
            v-if="gradesData.studyYear && selectedGrade"
            v-model:open="syncDialogOpen"
            :study-year-code="gradesData.studyYear.code"
            :grade-id="selectedGrade.id"
            @synced="loadSchedules()"
          />
          <GradeScheduleBulkTimeDialog
            v-if="gradesData.studyYear && selectedGrade"
            v-model:open="bulkTimeDialogOpen"
            :study-year-code="gradesData.studyYear.code"
            :grade-id="selectedGrade.id"
            @updated="loadSchedules()"
          />
          <GradeScheduleDeleteDialog
            v-if="gradesData.studyYear && selectedGrade"
            v-model:open="deleteDialogOpen"
            :study-year-code="gradesData.studyYear.code"
            :grade-id="selectedGrade.id"
            :schedule="deleteTarget"
            @deleted="onScheduleDeleted"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <UAlert
        v-if="gradesError"
        color="error"
        variant="subtle"
        :title="t('gradeSchedules.gradesError')"
        :description="gradesError.message"
        class="mb-4"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('gradeSchedules.retry')"
            @click="loadGrades()"
          />
        </template>
      </UAlert>

      <UAlert
        v-else-if="!isAwaitingSelection && gradesStatus === 'success' && !gradesData.studyYear"
        color="warning"
        variant="subtle"
        :title="t('gradeSchedules.noCurrentStudyYear')"
      />

      <div
        v-else-if="isLoadingGrades"
        class="space-y-2"
        :aria-label="t('gradeSchedules.loading')"
      >
        <div
          class="grid gap-4 px-3 py-2"
          :class="skeletonColumnCount === 5 ? 'grid-cols-5' : 'grid-cols-4'"
        >
          <USkeleton
            v-for="column in skeletonColumnCount"
            :key="`header-${column}`"
            class="h-4 w-full"
          />
        </div>
        <div
          v-for="row in 10"
          :key="`row-${row}`"
          class="grid gap-4 border-t border-default px-3 py-2"
          :class="skeletonColumnCount === 5 ? 'grid-cols-5' : 'grid-cols-4'"
        >
          <USkeleton
            v-for="column in skeletonColumnCount"
            :key="`cell-${row}-${column}`"
            class="h-7 w-full"
          />
        </div>
      </div>

      <template v-else-if="gradesData.studyYear">
        <div
          v-if="selectedGrade"
          class="flex flex-wrap items-center gap-3"
        >
          <div class="flex min-w-0 flex-1 flex-wrap items-center gap-2">
            <UInput
              v-model="searchQuery"
              icon="i-lucide-search"
              :placeholder="t('gradeSchedules.filters.namePlaceholder')"
              :aria-label="t('gradeSchedules.filters.nameLabel')"
              class="min-w-0 flex-1"
            />
            <USelectMenu
              v-model="selectedActivityTypeId"
              :items="activityTypeFilterItems"
              value-key="value"
              :placeholder="t('gradeSchedules.filters.activityTypePlaceholder')"
              :clear="true"
              :aria-label="t('gradeSchedules.filters.activityTypeLabel')"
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
          <div
            v-if="canModify"
            class="flex shrink-0 items-center"
          >
            <UButton
              :label="t('gradeSchedules.add')"
              icon="i-lucide-plus"
              class="rounded-r-none"
              @click="openCreate"
            />
            <UDropdownMenu
              :items="splitMenuItems"
              :content="{ align: 'end' }"
            >
              <UButton
                icon="i-lucide-chevron-down"
                :aria-label="t('gradeSchedules.sync.menuLabel')"
                class="rounded-l-none"
              />
            </UDropdownMenu>
          </div>
        </div>

        <div
          v-if="!selectedGrade"
          class="flex flex-1 items-center justify-center"
        >
          <div class="flex max-w-md flex-col items-center gap-2 text-center">
            <UIcon
              name="i-lucide-calendar-range"
              class="size-10 text-muted"
            />
            <h2 class="text-base font-semibold text-highlighted">
              {{ t('gradeSchedules.selectGradeTitle') }}
            </h2>
            <p class="text-sm text-muted">
              {{ t('gradeSchedules.selectGradeDescription') }}
            </p>
          </div>
        </div>

        <UAlert
          v-else-if="scheduleError"
          color="error"
          variant="subtle"
          :title="t('gradeSchedules.error')"
          :description="scheduleError.message"
          class="mb-4"
        >
          <template #actions>
            <UButton
              color="error"
              variant="outline"
              :label="t('gradeSchedules.retry')"
              @click="loadSchedules()"
            />
          </template>
        </UAlert>

        <div
          v-else-if="scheduleStatus === 'idle' || scheduleStatus === 'pending'"
          class="space-y-2"
          :aria-label="t('gradeSchedules.loading')"
        >
          <div
            class="grid gap-4 px-3 py-2"
            :class="skeletonColumnCount === 5 ? 'grid-cols-5' : 'grid-cols-4'"
          >
            <USkeleton
              v-for="column in skeletonColumnCount"
              :key="`schedule-header-${column}`"
              class="h-4 w-full"
            />
          </div>
          <div
            v-for="row in 10"
            :key="`schedule-row-${row}`"
            class="grid gap-4 border-t border-default px-3 py-2"
            :class="skeletonColumnCount === 5 ? 'grid-cols-5' : 'grid-cols-4'"
          >
            <USkeleton
              v-for="column in skeletonColumnCount"
              :key="`schedule-cell-${row}-${column}`"
              class="h-7 w-full"
            />
          </div>
        </div>

        <UTable
          v-else-if="scheduleStatus === 'success'"
          v-model:expanded="expanded"
          :grouping="grouping"
          :grouping-options="groupingOptions"
          :expanded-options="{ autoResetExpanded: false }"
          class="shrink-0"
          :data="rows"
          :columns="columns"
          :empty="t('gradeSchedules.empty')"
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
                :aria-label="row.getIsExpanded() ? t('gradeSchedules.collapseMonth') : t('gradeSchedules.expandMonth')"
                @click="row.toggleExpanded()"
              />
              <span class="font-semibold text-highlighted">{{ row.original.monthLabel }}</span>
            </div>
          </template>
        </UTable>

        <div
          v-if="selectedGrade && scheduleStatus === 'success'"
          class="mt-auto flex items-center gap-3 border-t border-default pt-4"
        >
          <div class="text-sm text-muted">
            {{ t('common.total', { count: rows.length }) }}
          </div>
        </div>
      </template>
    </template>
  </UDashboardPanel>
</template>

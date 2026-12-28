<script setup lang="ts">
import type { SplitterItem, TableColumn, TableRow } from '@nuxt/ui'
import type { Row } from '@tanstack/table-core'
import {
  listGrades,
  type GradeResponse,
  type StudyYearResponse
} from '~/generated-client'

interface GradesPageData {
  studyYear: StudyYearResponse | null
  items: GradeResponse[]
}

const { t } = useI18n()
const { selectedCode, isInitialized } = useSelectedStudyYear()

const UButton = resolveComponent('UButton')
const UTooltip = resolveComponent('UTooltip')

const formOpen = ref(false)
const editingGrade = ref<GradeResponse | null>(null)
const selectedGrade = ref<GradeResponse | null>(null)
const deleteOpen = ref(false)
const deleteTarget = ref<GradeResponse | null>(null)

const card = 'items-center justify-center text-muted font-medium'

const splitterItems: SplitterItem[] = [
  { slot: 'grades', defaultSize: 50, minSize: 20, class: card },
  { slot: 'units', defaultSize: 50, minSize: 20, class: card }
]

const splitterUi = {
  handle: 'data-[orientation=horizontal]:w-px data-[orientation=vertical]:h-px bg-border transition-colors data-[state=hover]:bg-primary data-[state=drag]:bg-primary'
}

function onSelect(_event: Event, row: TableRow<GradeResponse>): void {
  selectedGrade.value = row.original
}

function openCreate(): void {
  editingGrade.value = null
  formOpen.value = true
}

function openEdit(grade: GradeResponse): void {
  editingGrade.value = grade
  formOpen.value = true
}

function openDelete(grade: GradeResponse): void {
  deleteTarget.value = grade
  deleteOpen.value = true
}

function withTooltip(
  text: string,
  button: ReturnType<typeof h>
): ReturnType<typeof h> {
  return h(UTooltip, { text }, { default: () => button })
}

const data = ref<GradesPageData>({ studyYear: null, items: [] })
const status = ref<'idle' | 'pending' | 'success' | 'error'>('idle')
const error = ref<Error | null>(null)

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
    const result = await listGrades({
      path: { study_year_code: selectedCode.value }
    })
    if (requestId !== loadRequestId) {
      return
    }
    data.value = {
      studyYear: result.study_year,
      items: result.items
    }
    if (selectedGrade.value) {
      selectedGrade.value = result.items.find(item => item.code === selectedGrade.value?.code) ?? null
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
  void load()
}, { immediate: true })

const isAwaitingSelection = computed(() => !isInitialized.value)
const rows = computed(() => data.value?.items ?? [])
const canModify = computed(() => data.value?.studyYear != null
  && !data.value.studyYear.is_readonly)

const columns = computed<TableColumn<GradeResponse>[]>(() => {
  const baseColumns: TableColumn<GradeResponse>[] = [
    {
      accessorKey: 'code',
      header: t('grades.columns.code')
    },
    {
      accessorKey: 'name',
      header: t('grades.columns.name')
    },
    {
      accessorKey: 'unit_count',
      header: t('grades.columns.unitCount')
    }
  ]

  if (!canModify.value) {
    return baseColumns
  }

  return [
    ...baseColumns,
    {
      id: 'actions',
      cell: ({ row }) => h('div', { class: 'flex justify-end gap-1' }, [
        withTooltip(
          t('grades.actions.edit'),
          h(UButton, {
            'icon': 'i-lucide-pencil',
            'color': 'neutral',
            'variant': 'ghost',
            'size': 'sm',
            'aria-label': t('grades.actions.edit'),
            'onClick': (event: MouseEvent) => {
              event.stopPropagation()
              openEdit(row.original)
            }
          })
        ),
        withTooltip(
          t('grades.actions.delete'),
          h(UButton, {
            'icon': 'i-lucide-trash',
            'color': 'error',
            'variant': 'ghost',
            'size': 'sm',
            'aria-label': t('grades.actions.delete'),
            'onClick': (event: MouseEvent) => {
              event.stopPropagation()
              openDelete(row.original)
            }
          })
        )
      ])
    }
  ]
})

const columnCount = computed(() => columns.value.length)

const tableMeta = computed(() => ({
  class: {
    tr: (row: Row<GradeResponse>) =>
      row.original.code === selectedGrade.value?.code
        ? 'cursor-pointer bg-elevated/50'
        : 'cursor-pointer'
  }
}))
</script>

<template>
  <UDashboardPanel id="grades">
    <template #header>
      <UDashboardNavbar :title="t('grades.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <template v-if="data?.studyYear">
            <GradeFormDialog
              v-model:open="formOpen"
              :study-year-code="data.studyYear.code"
              :grade="editingGrade"
              @saved="load()"
            />
            <GradeDeleteDialog
              v-model:open="deleteOpen"
              :study-year-code="data.studyYear.code"
              :grade="deleteTarget"
              @deleted="load()"
            />
          </template>
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <UAlert
        v-if="error"
        color="error"
        variant="subtle"
        :title="t('grades.error')"
        :description="error.message"
        class="mb-4"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('grades.retry')"
            @click="load()"
          />
        </template>
      </UAlert>

      <UAlert
        v-else-if="!isAwaitingSelection && status === 'success' && !data?.studyYear"
        color="warning"
        variant="subtle"
        :title="t('grades.noCurrentStudyYear')"
      />

      <div
        v-if="isAwaitingSelection || status === 'pending' || data?.studyYear"
        class="min-h-0 flex-1"
      >
        <USplitter
          id="grades-splitter"
          :items="splitterItems"
          :ui="splitterUi"
          class="h-full overflow-hidden rounded-lg border border-default"
        >
          <template #grades>
            <div class="flex h-full w-full flex-col overflow-y-auto p-4">
              <div
                v-if="data?.studyYear"
                class="mb-4 flex items-center justify-between gap-3"
              >
                <h2 class="text-base font-semibold text-highlighted">
                  {{ t('grades.listTitle') }}
                </h2>
                <UButton
                  v-if="!data.studyYear.is_readonly"
                  :label="t('grades.add')"
                  icon="i-lucide-plus"
                  @click="openCreate"
                />
              </div>

              <div
                v-if="isAwaitingSelection || status === 'pending'"
                class="space-y-2"
                :aria-label="t('grades.loading')"
              >
                <div
                  class="grid gap-4 px-4 py-2"
                  :class="columnCount === 4 ? 'grid-cols-4' : columnCount === 3 ? 'grid-cols-3' : 'grid-cols-2'"
                >
                  <USkeleton
                    v-for="column in columnCount"
                    :key="`header-${column}`"
                    class="h-4 w-full"
                  />
                </div>
                <div
                  v-for="row in 8"
                  :key="`row-${row}`"
                  class="grid gap-4 border-t border-default px-4 py-3"
                  :class="columnCount === 4 ? 'grid-cols-4' : columnCount === 3 ? 'grid-cols-3' : 'grid-cols-2'"
                >
                  <USkeleton
                    v-for="column in columnCount"
                    :key="`cell-${row}-${column}`"
                    class="h-8 w-full"
                  />
                </div>
              </div>

              <UTable
                v-else-if="data?.studyYear"
                class="shrink-0"
                :data="rows"
                :columns="columns"
                :meta="tableMeta"
                :empty="t('grades.empty')"
                :ui="{
                  base: 'table-fixed border-separate border-spacing-0',
                  thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
                  tbody: '[&>tr]:last:[&>td]:border-b-0',
                  th: 'py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
                  td: 'border-b border-default',
                  separator: 'h-0'
                }"
                @select="onSelect"
              />

              <div
                v-if="data?.studyYear && status !== 'pending'"
                class="mt-auto flex items-center gap-3 border-t border-default pt-4"
              >
                <div class="text-sm text-muted">
                  {{ t('common.total', { count: rows.length }) }}
                </div>
              </div>
            </div>
          </template>

          <template #units>
            <UnitsList
              :study-year="data?.studyYear ?? null"
              :grade="selectedGrade"
              @changed="load()"
            />
          </template>
        </USplitter>
      </div>
    </template>
  </UDashboardPanel>
</template>

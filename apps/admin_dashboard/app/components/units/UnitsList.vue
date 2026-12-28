<script setup lang="ts">
import type { TableColumn } from '@nuxt/ui'
import {
  listUnits,
  type GradeResponse,
  type StudyYearResponse,
  type UnitResponse
} from '~/generated-client'
import { catechistLabel } from '~/utils/catechist'
import UnitDeleteDialog from '~/components/units/UnitDeleteDialog.vue'
import UnitFormDialog from '~/components/units/UnitFormDialog.vue'

const props = defineProps<{
  studyYear: StudyYearResponse | null
  grade: GradeResponse | null
}>()

const emit = defineEmits<{
  changed: []
}>()

const { t } = useI18n()

const UButton = resolveComponent('UButton')
const UTooltip = resolveComponent('UTooltip')

const formOpen = ref(false)
const editingUnit = ref<UnitResponse | null>(null)
const deleteOpen = ref(false)
const deleteTarget = ref<UnitResponse | null>(null)

const items = ref<UnitResponse[]>([])
const status = ref<'idle' | 'pending' | 'success' | 'error'>('idle')
const error = ref<Error | null>(null)

let loadRequestId = 0

function openCreate(): void {
  editingUnit.value = null
  formOpen.value = true
}

function openEdit(unit: UnitResponse): void {
  editingUnit.value = unit
  formOpen.value = true
}

function openDelete(unit: UnitResponse): void {
  deleteTarget.value = unit
  deleteOpen.value = true
}

function onUnitsChanged(): void {
  void load()
  emit('changed')
}

function withTooltip(
  text: string,
  button: ReturnType<typeof h>
): ReturnType<typeof h> {
  return h(UTooltip, { text }, { default: () => button })
}

function catechistCell(unit: UnitResponse) {
  const names = unit.catechists.map(catechist => catechistLabel(catechist))
  const count = h(
    'span',
    { class: 'cursor-default underline decoration-dotted underline-offset-2' },
    names.length
  )
  if (names.length === 0) {
    return count
  }
  return h(
    UTooltip,
    {
      content: { side: 'top' },
      ui: { content: 'h-auto py-2' }
    },
    {
      default: () => count,
      content: () => h(
        'div',
        { class: 'space-y-1 text-left text-xs' },
        names.map(name => h('div', name))
      )
    }
  )
}

async function load(): Promise<void> {
  const requestId = ++loadRequestId
  const studyYear = props.studyYear
  const grade = props.grade

  if (!studyYear || !grade) {
    items.value = []
    status.value = 'idle'
    error.value = null
    return
  }

  status.value = 'pending'
  error.value = null

  try {
    const result = await listUnits({
      path: { study_year_code: studyYear.code },
      query: { grade_code: grade.code }
    })
    if (requestId !== loadRequestId) {
      return
    }
    items.value = result.items
    status.value = 'success'
  } catch (err) {
    if (requestId !== loadRequestId) {
      return
    }
    error.value = err instanceof Error ? err : new Error(String(err))
    status.value = 'error'
  }
}

watch(
  () => [props.studyYear?.code, props.grade?.code],
  () => {
    formOpen.value = false
    deleteOpen.value = false
    editingUnit.value = null
    deleteTarget.value = null
    void load()
  },
  { immediate: true }
)

const canModify = computed(() => props.studyYear != null
  && !props.studyYear.is_readonly
  && props.grade != null)

const columns = computed<TableColumn<UnitResponse>[]>(() => {
  const baseColumns: TableColumn<UnitResponse>[] = [
    {
      accessorKey: 'code',
      header: t('units.columns.code')
    },
    {
      accessorKey: 'name',
      header: t('units.columns.name')
    },
    {
      id: 'catechists',
      header: t('units.columns.catechists'),
      cell: ({ row }) => catechistCell(row.original)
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
          t('units.actions.edit'),
          h(UButton, {
            'icon': 'i-lucide-pencil',
            'color': 'neutral',
            'variant': 'ghost',
            'size': 'sm',
            'aria-label': t('units.actions.edit'),
            'onClick': (event: MouseEvent) => {
              event.stopPropagation()
              openEdit(row.original)
            }
          })
        ),
        withTooltip(
          t('units.actions.delete'),
          h(UButton, {
            'icon': 'i-lucide-trash',
            'color': 'error',
            'variant': 'ghost',
            'size': 'sm',
            'aria-label': t('units.actions.delete'),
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
const isPending = computed(() => status.value === 'pending')

const skeletonGridClass = computed(() => {
  switch (columnCount.value) {
    case 4:
      return 'grid-cols-4'
    case 3:
      return 'grid-cols-3'
    default:
      return 'grid-cols-2'
  }
})
</script>

<template>
  <div class="flex h-full w-full flex-col overflow-y-auto p-4">
    <div
      v-if="grade"
      class="mb-4 flex items-center justify-between gap-3"
    >
      <h2 class="text-base font-semibold text-highlighted">
        {{ t('units.listTitle', { name: grade.name }) }}
      </h2>
      <UButton
        v-if="canModify && studyYear"
        :label="t('units.add')"
        icon="i-lucide-plus"
        @click="openCreate"
      />
    </div>

    <template v-if="studyYear && grade">
      <UnitFormDialog
        v-if="canModify"
        v-model:open="formOpen"
        :study-year-code="studyYear.code"
        :grade="grade"
        :unit="editingUnit"
        @saved="onUnitsChanged"
      />
      <UnitDeleteDialog
        v-if="canModify"
        v-model:open="deleteOpen"
        :study-year-code="studyYear.code"
        :unit="deleteTarget"
        @deleted="onUnitsChanged"
      />

      <UAlert
        v-if="error"
        color="error"
        variant="subtle"
        :title="t('units.error')"
        :description="error.message"
        class="mb-4"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('units.retry')"
            @click="load()"
          />
        </template>
      </UAlert>

      <div
        v-if="isPending"
        class="space-y-2"
        :aria-label="t('units.loading')"
      >
        <div
          class="grid gap-4 px-4 py-2"
          :class="skeletonGridClass"
        >
          <USkeleton
            v-for="column in columnCount"
            :key="`header-${column}`"
            class="h-4 w-full"
          />
        </div>
        <div
          v-for="row in 6"
          :key="`row-${row}`"
          class="grid gap-4 border-t border-default px-4 py-3"
          :class="skeletonGridClass"
        >
          <USkeleton
            v-for="column in columnCount"
            :key="`cell-${row}-${column}`"
            class="h-8 w-full"
          />
        </div>
      </div>

      <UTable
        v-else-if="status === 'success'"
        class="shrink-0"
        :data="items"
        :columns="columns"
        :empty="t('units.empty')"
        :ui="{
          base: 'table-fixed border-separate border-spacing-0',
          thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
          tbody: '[&>tr]:last:[&>td]:border-b-0',
          th: 'py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
          td: 'border-b border-default',
          separator: 'h-0'
        }"
      />

      <div
        v-if="status === 'success'"
        class="mt-auto flex items-center gap-3 border-t border-default pt-4"
      >
        <div class="text-sm text-muted">
          {{ t('common.total', { count: items.length }) }}
        </div>
      </div>
    </template>

    <div
      v-else
      class="flex flex-1 items-center justify-center"
    >
      <div class="flex max-w-md flex-col items-center gap-2 text-center">
        <UIcon
          name="i-lucide-calendar-range"
          class="size-10 text-muted"
        />
        <h2 class="text-base font-semibold text-highlighted">
          {{ t('units.selectGradeTitle') }}
        </h2>
        <p class="text-sm text-muted">
          {{ t('units.selectGradeDescription') }}
        </p>
      </div>
    </div>
  </div>
</template>

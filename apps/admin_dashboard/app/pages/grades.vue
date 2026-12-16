<script setup lang="ts">
import type { TableColumn } from '@nuxt/ui'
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

const formOpen = ref(false)

function openCreate(): void {
  formOpen.value = true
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

const columns: TableColumn<GradeResponse>[] = [
  {
    accessorKey: 'code',
    header: t('grades.columns.code')
  },
  {
    accessorKey: 'name',
    header: t('grades.columns.name')
  }
]
</script>

<template>
  <UDashboardPanel id="grades">
    <template #header>
      <UDashboardNavbar :title="t('grades.title')">
        <template #leading>
          <UDashboardSidebarCollapse />
        </template>

        <template #right>
          <UButton
            v-if="data?.studyYear && !data.studyYear.is_readonly"
            :label="t('grades.add')"
            icon="i-lucide-plus"
            @click="openCreate"
          />
          <GradeFormDialog
            v-if="data?.studyYear"
            v-model:open="formOpen"
            :study-year-code="data.studyYear.code"
            @saved="load()"
          />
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
        v-if="isAwaitingSelection || status === 'pending'"
        class="space-y-2"
        :aria-label="t('grades.loading')"
      >
        <div class="grid grid-cols-2 gap-4 px-4 py-2">
          <USkeleton
            v-for="column in 2"
            :key="`header-${column}`"
            class="h-4 w-full"
          />
        </div>
        <div
          v-for="row in 8"
          :key="`row-${row}`"
          class="grid grid-cols-2 gap-4 border-t border-default px-4 py-3"
        >
          <USkeleton
            v-for="column in 2"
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
        :empty="t('grades.empty')"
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

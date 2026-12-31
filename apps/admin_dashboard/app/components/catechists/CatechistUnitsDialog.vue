<script setup lang="ts">
import {
  listUnitOptions,
  setCatechistUnits,
  type ApplicationDirectoryCatechistResponsesCatechistResponse,
  type UnitOptionResponse
} from '~/generated-client'
import { catechistLabel } from '~/utils/catechist'

const props = defineProps<{
  catechist: ApplicationDirectoryCatechistResponsesCatechistResponse | null
  studyYearCode: string | null
}>()

const emit = defineEmits<{
  changed: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const CONFLICT_STATUS = 409
const CATECHIST_INACTIVE_DETAIL = 'catechist_inactive'

const submitting = ref(false)
const unitOptions = ref<UnitOptionResponse[]>([])
const selectedUnitIds = ref<string[]>([])
const studyYearName = ref<string | null>(null)
const optionsStatus = ref<'idle' | 'pending' | 'success' | 'error'>('idle')

let loadRequestId = 0

const unitItems = computed(() => unitOptions.value.map(unit => ({
  label: `${unit.grade_name} · ${unit.name} (${unit.code})`,
  value: unit.id
})))

const canSubmit = computed(() => (
  !submitting.value
  && optionsStatus.value === 'success'
  && props.catechist !== null
  && props.studyYearCode !== null
))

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

function errorDetail(error: unknown): string | undefined {
  if (typeof error !== 'object' || error === null) {
    return undefined
  }
  const record = error as {
    detail?: unknown
    data?: { detail?: unknown }
  }
  if (typeof record.detail === 'string') {
    return record.detail
  }
  if (typeof record.data?.detail === 'string') {
    return record.data.detail
  }
  return undefined
}

async function loadOptions(): Promise<void> {
  const studyYearCode = props.studyYearCode
  const requestId = ++loadRequestId

  if (studyYearCode === null) {
    unitOptions.value = []
    optionsStatus.value = 'error'
    return
  }

  optionsStatus.value = 'pending'

  try {
    const result = await listUnitOptions({
      path: { study_year_code: studyYearCode }
    })
    if (requestId !== loadRequestId) {
      return
    }
    unitOptions.value = result.items
    studyYearName.value = result.study_year.name
    const availableIds = new Set(result.items.map(unit => unit.id))
    selectedUnitIds.value = selectedUnitIds.value.filter(id => availableIds.has(id))
    optionsStatus.value = 'success'
  } catch {
    if (requestId !== loadRequestId) {
      return
    }
    optionsStatus.value = 'error'
  }
}

watch(
  () => [open.value, props.catechist?.id, props.studyYearCode],
  ([isOpen]) => {
    if (!isOpen) {
      loadRequestId += 1
      return
    }
    selectedUnitIds.value = props.catechist?.current_units.map(unit => unit.id) ?? []
    studyYearName.value = null
    void loadOptions()
  }
)

async function onSubmit(): Promise<void> {
  if (!canSubmit.value || props.catechist === null || props.studyYearCode === null) {
    return
  }

  const catechist = props.catechist
  const studyYearCode = props.studyYearCode
  submitting.value = true

  try {
    await setCatechistUnits({
      path: {
        study_year_code: studyYearCode,
        catechist_id: catechist.id
      },
      body: { unit_ids: selectedUnitIds.value }
    })

    toast.add({
      title: t('dictionary.catechists.unitsDialog.successTitle'),
      description: t('dictionary.catechists.unitsDialog.success', {
        name: catechistLabel(catechist)
      }),
      color: 'success'
    })

    open.value = false
    emit('changed')
  } catch (error) {
    const status = errorStatus(error)

    if (status === NOT_FOUND_STATUS) {
      toast.add({
        title: t('dictionary.catechists.unitsDialog.notFound'),
        color: 'error'
      })

      open.value = false
      emit('changed')
      return
    }

    if (status === CONFLICT_STATUS) {
      toast.add({
        title: errorDetail(error) === CATECHIST_INACTIVE_DETAIL
          ? t('dictionary.catechists.unitsDialog.inactive')
          : t('dictionary.catechists.unitsDialog.readonly'),
        color: 'error'
      })
      return
    }

    toast.add({
      title: t('dictionary.catechists.unitsDialog.error'),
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
    :title="t('dictionary.catechists.unitsDialog.title')"
    :dismissible="!submitting"
    :close="!submitting"
  >
    <template #body>
      <div class="space-y-4">
        <p class="text-sm text-muted">
          {{
            t('dictionary.catechists.unitsDialog.description', {
              studyYear: studyYearName ?? studyYearCode ?? ''
            })
          }}
        </p>

        <div
          v-if="catechist"
          class="space-y-1 rounded-lg border border-default p-3 text-sm"
        >
          <p>
            <span class="text-muted">
              {{ t('dictionary.catechists.unitsDialog.catechistLabel') }}:
            </span>
            <span class="font-semibold">{{ catechistLabel(catechist) }}</span>
          </p>
          <p>
            <span class="text-muted">
              {{ t('dictionary.catechists.unitsDialog.studyYearLabel') }}:
            </span>
            <span class="font-semibold">
              {{
                studyYearName
                  ? `${studyYearName} (${studyYearCode})`
                  : studyYearCode
              }}
            </span>
          </p>
        </div>

        <div
          v-if="optionsStatus === 'pending' || optionsStatus === 'idle'"
          class="space-y-3"
        >
          <USkeleton class="h-4 w-24" />
          <USkeleton class="h-8 w-full" />
        </div>

        <UAlert
          v-else-if="optionsStatus === 'error'"
          color="error"
          variant="subtle"
          :title="t('dictionary.catechists.unitsDialog.loadError')"
        >
          <template #actions>
            <UButton
              color="error"
              variant="outline"
              :label="t('dictionary.catechists.unitsDialog.retry')"
              @click="loadOptions"
            />
          </template>
        </UAlert>

        <div
          v-else-if="unitOptions.length === 0"
          class="rounded-lg border border-dashed border-default p-4 text-center text-sm text-muted"
        >
          {{ t('dictionary.catechists.unitsDialog.noUnits') }}
        </div>

        <div
          v-else
          class="space-y-2"
        >
          <div class="flex items-center justify-between gap-2">
            <span class="text-sm font-medium text-highlighted">
              {{ t('dictionary.catechists.unitsDialog.unitsLabel') }}
            </span>
            <UButton
              color="neutral"
              variant="ghost"
              size="xs"
              :label="t('dictionary.catechists.unitsDialog.clearAll')"
              :disabled="submitting || selectedUnitIds.length === 0"
              @click="selectedUnitIds = []"
            />
          </div>

          <USelectMenu
            v-model="selectedUnitIds"
            :items="unitItems"
            value-key="value"
            multiple
            :placeholder="t('dictionary.catechists.unitsDialog.unitsPlaceholder')"
            :disabled="submitting"
            class="w-full"
          />
        </div>
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('dictionary.catechists.unitsDialog.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('dictionary.catechists.unitsDialog.save')"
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

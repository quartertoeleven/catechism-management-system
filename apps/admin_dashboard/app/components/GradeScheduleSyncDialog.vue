<script setup lang="ts">
import * as z from 'zod'
import type { CalendarDate } from '@internationalized/date'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  listScheduleActivityTypes,
  syncGradeSchedules
} from '~/generated-client'
import { scheduleColorValue } from '~/utils/general-schedule'

const props = defineProps<{
  studyYearCode: string
  gradeCode: string
}>()

const emit = defineEmits<{
  synced: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const READONLY_STATUS = 409
const INVALID_PERIOD_STATUS = 422

interface ActivityTypeOption {
  id: string
  label: string
  color: string | undefined
}

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const activityTypes = ref<ActivityTypeOption[]>([])
const activityTypesStatus = ref<'pending' | 'success' | 'error'>('pending')

const state = shallowReactive({
  activityTypeIds: [] as string[],
  syncName: true,
  syncStartTime: true,
  syncEndTime: true,
  syncDetail: true,
  newEndTime: true,
  newDetail: true
})

const rangeStart = ref<CalendarDate | undefined>()
const rangeEnd = ref<CalendarDate | undefined>()

const displayRange = computed(() => {
  if (!rangeStart.value) {
    return t('gradeSchedules.sync.dateRangeAll')
  }
  const start = formatCalendarDate(rangeStart.value)
  if (!rangeEnd.value) {
    return start
  }
  return `${start} - ${formatCalendarDate(rangeEnd.value)}`
})

const calendarRange = computed({
  get: () => ({
    start: rangeStart.value ?? undefined,
    end: rangeEnd.value ?? undefined
  }),
  set: (value: {
    start?: CalendarDate | null
    end?: CalendarDate | null
  }) => {
    rangeStart.value = value.start ?? undefined
    rangeEnd.value = value.end ?? undefined
  }
})

const schema = computed(() => z.object({
  activityTypeIds: z
    .array(z.string())
    .min(1, t('gradeSchedules.sync.validation.activityTypesRequired')),
  syncName: z.boolean(),
  syncStartTime: z.boolean(),
  syncEndTime: z.boolean(),
  syncDetail: z.boolean(),
  newEndTime: z.boolean(),
  newDetail: z.boolean()
}))

type Schema = z.output<typeof schema.value>

const canSubmit = computed(
  () => !submitting.value && activityTypesStatus.value === 'success'
)

function formatCalendarDate(value: CalendarDate): string {
  return `${String(value.day).padStart(2, '0')}/${String(value.month).padStart(2, '0')}/${value.year}`
}

function clearRange(): void {
  rangeStart.value = undefined
  rangeEnd.value = undefined
}

function reset(): void {
  state.activityTypeIds = []
  state.syncName = true
  state.syncStartTime = true
  state.syncEndTime = true
  state.syncDetail = true
  state.newEndTime = true
  state.newDetail = true
  clearRange()
}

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

async function loadActivityTypes(): Promise<void> {
  activityTypesStatus.value = 'pending'

  try {
    const result = await listScheduleActivityTypes({})
    activityTypes.value = result.items.map(item => ({
      id: item.id,
      label: item.name,
      color: scheduleColorValue(item.color)
    }))
    activityTypesStatus.value = 'success'
  } catch {
    activityTypesStatus.value = 'error'
  }
}

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  reset()
  void loadActivityTypes()
})

async function onSubmit(event: FormSubmitEvent<Schema>): Promise<void> {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true

  try {
    const dateFrom = rangeStart.value
      ? rangeStart.value.toString().slice(0, 10)
      : null
    const dateTo = rangeEnd.value
      ? rangeEnd.value.toString().slice(0, 10)
      : dateFrom

    const result = await syncGradeSchedules({
      path: {
        study_year_code: props.studyYearCode,
        grade_code: props.gradeCode
      },
      body: {
        date_from: dateFrom,
        date_to: dateTo,
        schedule_activity_type_ids: event.data.activityTypeIds,
        sync_name: event.data.syncName,
        sync_start_time: event.data.syncStartTime,
        sync_end_time: event.data.syncEndTime,
        sync_detail: event.data.syncDetail,
        create_end_time: event.data.newEndTime,
        create_detail: event.data.newDetail
      }
    })

    toast.add({
      title: t('gradeSchedules.sync.success', {
        created: result.created,
        updated: result.updated
      }),
      color: 'success'
    })
    emit('synced')
    open.value = false
  } catch (error) {
    const status = errorStatus(error)

    let description: string | undefined
    if (status === NOT_FOUND_STATUS) {
      description = t('gradeSchedules.sync.notFound')
    } else if (status === READONLY_STATUS) {
      description = t('gradeSchedules.sync.readonly')
    } else if (status === INVALID_PERIOD_STATUS) {
      description = t('gradeSchedules.sync.periodInvalid')
    }

    toast.add({
      title: t('gradeSchedules.sync.failed'),
      description,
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
    :title="t('gradeSchedules.sync.title')"
    :dismissible="!submitting"
  >
    <template #body>
      <div
        v-if="activityTypesStatus === 'pending'"
        class="space-y-4"
      >
        <div class="space-y-2">
          <USkeleton class="h-4 w-24" />
          <USkeleton class="h-8 w-64" />
        </div>
        <div class="space-y-2">
          <USkeleton class="h-4 w-28" />
          <USkeleton class="h-8 w-full" />
        </div>
        <div class="space-y-2 rounded-lg border border-default p-3">
          <USkeleton class="h-4 w-28" />
          <USkeleton class="h-3 w-56" />
          <div class="flex flex-col gap-2">
            <USkeleton
              v-for="item in 4"
              :key="`sync-field-${item}`"
              class="h-4 w-20"
            />
          </div>
        </div>
        <div class="space-y-2 rounded-lg border border-default p-3">
          <USkeleton class="h-4 w-36" />
          <USkeleton class="h-3 w-52" />
          <div class="flex flex-col gap-2">
            <USkeleton
              v-for="item in 2"
              :key="`new-sync-field-${item}`"
              class="h-4 w-24"
            />
          </div>
        </div>
      </div>

      <UAlert
        v-else-if="activityTypesStatus === 'error'"
        color="error"
        variant="subtle"
        :title="t('gradeSchedules.sync.activityTypesLoadError')"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('gradeSchedules.retry')"
            @click="loadActivityTypes"
          />
        </template>
      </UAlert>

      <UForm
        v-else
        ref="formRef"
        :schema="schema"
        :state="state"
        :disabled="submitting"
        class="space-y-4"
        @submit="onSubmit"
      >
        <UFormField
          :label="t('gradeSchedules.sync.dateRange')"
          name="dateRange"
        >
          <UPopover :content="{ align: 'start' }">
            <UButton
              type="button"
              color="neutral"
              variant="outline"
              trailing-icon="i-lucide-calendar"
              :label="displayRange"
              class="w-full justify-between"
              :disabled="submitting"
            />
            <template #content>
              <div class="flex flex-col">
                <UCalendar
                  v-model="calendarRange"
                  locale="vi"
                  :number-of-months="2"
                  range
                />
                <div class="flex justify-end border-t border-default p-2">
                  <UButton
                    type="button"
                    color="neutral"
                    variant="ghost"
                    size="xs"
                    :label="t('gradeSchedules.sync.clearRange')"
                    :disabled="submitting"
                    @click="clearRange"
                  />
                </div>
              </div>
            </template>
          </UPopover>
        </UFormField>

        <UFormField
          :label="t('gradeSchedules.sync.activityTypes')"
          name="activityTypeIds"
          required
        >
          <USelectMenu
            v-model="state.activityTypeIds"
            :items="activityTypes"
            value-key="id"
            multiple
            :placeholder="t('gradeSchedules.sync.activityTypesPlaceholder')"
            class="w-full"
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
        </UFormField>

        <section class="space-y-2 rounded-lg border border-default p-3">
          <div class="space-y-1">
            <p class="text-sm font-medium text-highlighted">
              {{ t('gradeSchedules.sync.syncFields') }}
            </p>
            <p class="text-xs text-muted">
              {{ t('gradeSchedules.sync.syncFieldsHint') }}
            </p>
          </div>
          <div class="flex flex-col gap-2">
            <UCheckbox
              v-model="state.syncName"
              :label="t('gradeSchedules.sync.fields.name')"
              :disabled="submitting"
            />
            <UCheckbox
              v-model="state.syncStartTime"
              :label="t('gradeSchedules.sync.fields.startTime')"
              :disabled="submitting"
            />
            <UCheckbox
              v-model="state.syncEndTime"
              :label="t('gradeSchedules.sync.fields.endTime')"
              :disabled="submitting"
            />
            <UCheckbox
              v-model="state.syncDetail"
              :label="t('gradeSchedules.sync.fields.detail')"
              :disabled="submitting"
            />
          </div>
        </section>

        <section class="space-y-2 rounded-lg border border-default p-3">
          <div class="space-y-1">
            <p class="text-sm font-medium text-highlighted">
              {{ t('gradeSchedules.sync.newFieldsTitle') }}
            </p>
            <p class="text-xs text-muted">
              {{ t('gradeSchedules.sync.newFieldsHint') }}
            </p>
          </div>
          <div class="flex flex-col gap-2">
            <UCheckbox
              v-model="state.newEndTime"
              :label="t('gradeSchedules.sync.newFields.endTime')"
              :disabled="submitting"
            />
            <UCheckbox
              v-model="state.newDetail"
              :label="t('gradeSchedules.sync.newFields.detail')"
              :disabled="submitting"
            />
          </div>
        </section>
      </UForm>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('gradeSchedules.form.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('gradeSchedules.sync.submit')"
          color="primary"
          variant="solid"
          type="button"
          :loading="submitting"
          :disabled="!canSubmit"
          @click="formRef?.submit()"
        />
      </div>
    </template>
  </UModal>
</template>

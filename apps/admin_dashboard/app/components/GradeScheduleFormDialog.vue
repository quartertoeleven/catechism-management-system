<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  CalendarDateTime,
  Time,
  fromAbsolute,
  toCalendarDate,
  toZoned,
  type DateValue
} from '@internationalized/date'
import {
  createGradeSchedule,
  getGradeSchedule,
  listGeneralSchedules,
  listScheduleActivityTypes,
  updateGradeSchedule,
  type GeneralScheduleResponse,
  type GradeScheduleResponse,
  type ScheduleActivityTypeResponse
} from '~/generated-client'
import {
  GRADE_SCHEDULE_NAME_MAX_LENGTH,
  SCHEDULE_TIME_ZONE,
  formatScheduleDate,
  scheduleColorValue
} from '~/utils/general-schedule'

const props = defineProps<{
  studyYearCode: string
  gradeCode: string
  schedule: GradeScheduleResponse | null
}>()

const emit = defineEmits<{
  saved: [startAt: string]
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const READONLY_STATUS = 409
const INVALID_PERIOD_STATUS = 422

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const loadingActivityTypes = ref(false)
const loadingGeneralSchedules = ref(false)
const loadingSchedule = ref(false)
const activityTypesError = ref(false)
const generalSchedulesError = ref(false)
const scheduleErrorStatus = ref<number | undefined>()
const activityTypes = ref<ScheduleActivityTypeResponse[]>([])
const generalSchedules = ref<GeneralScheduleResponse[]>([])
const loadedSchedule = ref<GradeScheduleResponse | null>(null)
const startDatePickerOpen = ref(false)
const endDatePickerOpen = ref(false)

const state = shallowReactive({
  generalScheduleId: undefined as string | undefined,
  scheduleActivityTypeId: '',
  name: '',
  startDate: undefined as DateValue | undefined,
  startTime: undefined as Time | undefined,
  hasEnd: false,
  endDate: undefined as DateValue | undefined,
  endTime: undefined as Time | undefined,
  detail: '',
  isAttendanceCheck: true
})

const isEdit = computed(() => props.schedule !== null)

const currentSchedule = computed(() => loadedSchedule.value)

const isLoading = computed(
  () => loadingActivityTypes.value
    || loadingGeneralSchedules.value
    || loadingSchedule.value
)

const lookupErrorTitle = computed(() => activityTypesError.value
  ? t('gradeSchedules.form.activityTypesError')
  : t('gradeSchedules.form.generalSchedulesError'))

const activityTypeItems = computed(() => activityTypes.value
  .filter(activityType => activityType.is_active
    || activityType.id === currentSchedule.value?.schedule_activity_type_id)
  .map(activityType => ({
    label: `${activityType.code} - ${activityType.name}`,
    value: activityType.id
  })))

const generalScheduleItems = computed(() => generalSchedules.value.map(
  schedule => ({
    id: schedule.id,
    label: `${formatScheduleDate(schedule.start_at)} - ${schedule.schedule_activity_type_name} - ${schedule.name}`,
    name: schedule.name,
    activityTypeName: schedule.schedule_activity_type_name,
    color: scheduleColorValue(schedule.schedule_activity_type_color)
  })
))

const title = computed(() => isEdit.value
  ? t('gradeSchedules.form.editTitle')
  : t('gradeSchedules.form.title'))

const description = computed(() => isEdit.value
  ? t('gradeSchedules.form.editDescription')
  : t('gradeSchedules.form.description'))

const submitLabel = computed(() => isEdit.value
  ? t('gradeSchedules.form.save')
  : t('gradeSchedules.form.submit'))

const startDateRequired = z.custom<DateValue>(
  value => value !== undefined && value !== null,
  { message: t('gradeSchedules.form.validation.startDateRequired') }
)

const startTimeRequired = z.custom<Time>(
  value => value !== undefined && value !== null,
  { message: t('gradeSchedules.form.validation.startTimeRequired') }
)

const schema = computed(() => z.object({
  generalScheduleId: z.string().optional(),
  scheduleActivityTypeId: z.string()
    .min(1, t('gradeSchedules.form.validation.activityTypeRequired')),
  name: z.string()
    .trim()
    .min(1, t('gradeSchedules.form.validation.nameRequired'))
    .max(
      GRADE_SCHEDULE_NAME_MAX_LENGTH,
      t('gradeSchedules.form.validation.nameMax', {
        max: GRADE_SCHEDULE_NAME_MAX_LENGTH
      })
    ),
  startDate: startDateRequired,
  startTime: startTimeRequired,
  hasEnd: z.boolean(),
  endDate: z.custom<DateValue | undefined>().optional(),
  endTime: z.custom<Time | undefined>().optional(),
  detail: z.string().trim(),
  isAttendanceCheck: z.boolean()
}).superRefine((value, context) => {
  if (!value.hasEnd) {
    return
  }

  if (value.endDate === undefined || value.endDate === null) {
    context.addIssue({
      code: 'custom',
      path: ['endDate'],
      message: t('gradeSchedules.form.validation.endDateRequired')
    })
    return
  }

  if (value.endTime === undefined || value.endTime === null) {
    context.addIssue({
      code: 'custom',
      path: ['endTime'],
      message: t('gradeSchedules.form.validation.endTimeRequired')
    })
    return
  }

  const endAt = instantOf(value.endDate, value.endTime)
  const startAt = instantOf(value.startDate, value.startTime)

  if (endAt < startAt) {
    context.addIssue({
      code: 'custom',
      path: ['endDate'],
      message: t('gradeSchedules.form.validation.endBeforeStart')
    })
  }
}))

type Schema = z.output<typeof schema.value>

const canSubmit = computed(() => !submitting.value
  && !loadingActivityTypes.value
  && !loadingGeneralSchedules.value
  && !loadingSchedule.value
  && scheduleErrorStatus.value === undefined)

const scheduleErrorTitle = computed(() => scheduleErrorStatus.value === NOT_FOUND_STATUS
  ? t('gradeSchedules.form.scheduleNotFound')
  : t('gradeSchedules.form.scheduleLoadError'))

function instantOf(date: DateValue, time: Time): Date {
  const dateTime = new CalendarDateTime(
    date.year,
    date.month,
    date.day,
    time.hour,
    time.minute
  )
  return toZoned(dateTime, SCHEDULE_TIME_ZONE).toDate()
}

function zonedParts(value: string): { date: DateValue, time: Time } {
  const zoned = fromAbsolute(new Date(value).getTime(), SCHEDULE_TIME_ZONE)
  return {
    date: toCalendarDate(zoned),
    time: new Time(zoned.hour, zoned.minute)
  }
}

function fillForm(schedule: GradeScheduleResponse): void {
  state.generalScheduleId = schedule.general_schedule_id ?? undefined
  state.scheduleActivityTypeId = schedule.schedule_activity_type_id
  state.name = schedule.name
  state.detail = schedule.detail ?? ''
  state.isAttendanceCheck = schedule.is_attendance_check

  const start = zonedParts(schedule.start_at)
  state.startDate = start.date
  state.startTime = start.time

  if (schedule.end_at === null) {
    state.hasEnd = false
    state.endDate = undefined
    state.endTime = undefined
    return
  }

  const end = zonedParts(schedule.end_at)
  state.hasEnd = true
  state.endDate = end.date
  state.endTime = end.time
}

function fillFormFromGeneralSchedule(schedule: GeneralScheduleResponse): void {
  state.scheduleActivityTypeId = schedule.schedule_activity_type_id
  state.name = schedule.name
  state.detail = schedule.detail ?? ''
  state.isAttendanceCheck = schedule.is_attendance_check

  const start = zonedParts(schedule.start_at)
  state.startDate = start.date
  state.startTime = start.time

  if (schedule.end_at === null) {
    state.hasEnd = false
    state.endDate = undefined
    state.endTime = undefined
  } else {
    const end = zonedParts(schedule.end_at)
    state.hasEnd = true
    state.endDate = end.date
    state.endTime = end.time
  }

  startDatePickerOpen.value = false
  endDatePickerOpen.value = false
}

function onGeneralScheduleSelect(value: string | null | undefined): void {
  state.generalScheduleId = value ?? undefined
  if (!value) {
    return
  }

  const source = generalSchedules.value.find(item => item.id === value)
  if (source !== undefined) {
    fillFormFromGeneralSchedule(source)
  }
}

function resetForm(): void {
  state.generalScheduleId = undefined
  state.scheduleActivityTypeId = ''
  state.name = ''
  state.startDate = undefined
  state.startTime = undefined
  state.hasEnd = false
  state.endDate = undefined
  state.endTime = undefined
  state.detail = ''
  state.isAttendanceCheck = true
  startDatePickerOpen.value = false
  endDatePickerOpen.value = false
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
  loadingActivityTypes.value = true
  activityTypesError.value = false

  try {
    const result = await listScheduleActivityTypes({})
    activityTypes.value = result.items
  } catch {
    activityTypesError.value = true
  } finally {
    loadingActivityTypes.value = false
  }
}

async function loadGeneralSchedules(): Promise<void> {
  loadingGeneralSchedules.value = true
  generalSchedulesError.value = false

  try {
    const result = await listGeneralSchedules({
      path: { study_year_code: props.studyYearCode }
    })
    generalSchedules.value = result.items
  } catch {
    generalSchedulesError.value = true
  } finally {
    loadingGeneralSchedules.value = false
  }
}

async function loadSchedule(): Promise<void> {
  const schedule = props.schedule
  if (schedule === null) {
    return
  }

  loadingSchedule.value = true
  scheduleErrorStatus.value = undefined

  try {
    const result = await getGradeSchedule({
      path: {
        study_year_code: props.studyYearCode,
        grade_code: props.gradeCode,
        schedule_id: schedule.id
      }
    })
    loadedSchedule.value = result
    fillForm(result)
  } catch (error) {
    scheduleErrorStatus.value = errorStatus(error) ?? 0
  } finally {
    loadingSchedule.value = false
  }
}

function retryLoad(): void {
  void loadActivityTypes()
  void loadGeneralSchedules()
  if (props.schedule !== null) {
    void loadSchedule()
  }
}

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }

  resetForm()
  loadedSchedule.value = null
  scheduleErrorStatus.value = undefined
  if (props.schedule !== null) {
    void loadSchedule()
  }
  void loadActivityTypes()
  void loadGeneralSchedules()
})

watch(() => state.hasEnd, (hasEnd) => {
  if (!hasEnd) {
    state.endDate = undefined
    state.endTime = undefined
  }
})

async function onSubmit(event: FormSubmitEvent<Schema>): Promise<void> {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true

  try {
    const endAt = event.data.hasEnd
      && event.data.endDate !== undefined
      && event.data.endTime !== undefined
      ? instantOf(event.data.endDate, event.data.endTime).toISOString()
      : null

    const body = {
      general_schedule_id: event.data.generalScheduleId ?? null,
      schedule_activity_type_id: event.data.scheduleActivityTypeId,
      name: event.data.name,
      start_at: instantOf(
        event.data.startDate,
        event.data.startTime
      ).toISOString(),
      end_at: endAt,
      detail: event.data.detail === '' ? null : event.data.detail,
      is_attendance_check: event.data.isAttendanceCheck
    }

    const saved = isEdit.value && currentSchedule.value !== null
      ? await updateGradeSchedule({
          path: {
            study_year_code: props.studyYearCode,
            grade_code: props.gradeCode,
            schedule_id: currentSchedule.value.id
          },
          body
        })
      : await createGradeSchedule({
          path: {
            study_year_code: props.studyYearCode,
            grade_code: props.gradeCode
          },
          body
        })

    toast.add({
      title: isEdit.value
        ? t('gradeSchedules.form.updateSuccessTitle')
        : t('gradeSchedules.form.successTitle'),
      description: isEdit.value
        ? t('gradeSchedules.form.updateSuccess', { name: saved.name })
        : t('gradeSchedules.form.success', { name: saved.name }),
      color: 'success'
    })

    open.value = false
    emit('saved', saved.start_at)
  } catch (error) {
    const status = errorStatus(error)

    let description: string | undefined
    if (status === NOT_FOUND_STATUS) {
      description = isEdit.value
        ? t('gradeSchedules.form.scheduleNotFound')
        : t('gradeSchedules.form.notFound')
    } else if (status === READONLY_STATUS) {
      description = t('gradeSchedules.form.readonly')
    } else if (status === INVALID_PERIOD_STATUS) {
      description = t('gradeSchedules.form.periodInvalid')
    }

    toast.add({
      title: isEdit.value
        ? t('gradeSchedules.form.updateError')
        : t('gradeSchedules.form.error'),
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
    :title="title"
    :description="description"
    :ui="{ description: 'mt-0.5 text-muted text-sm' }"
  >
    <template #body>
      <div
        v-if="isLoading"
        class="space-y-4"
      >
        <div class="space-y-2">
          <USkeleton class="h-4 w-32" />
          <USkeleton class="h-8 w-full" />
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="space-y-2">
            <USkeleton class="h-4 w-24" />
            <USkeleton class="h-8 w-full" />
          </div>
          <div class="space-y-2">
            <USkeleton class="h-4 w-16" />
            <USkeleton class="h-8 w-full" />
          </div>
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div class="space-y-2">
            <USkeleton class="h-4 w-20" />
            <USkeleton class="h-8 w-full" />
          </div>
          <div class="space-y-2">
            <USkeleton class="h-4 w-16" />
            <USkeleton class="h-8 w-full" />
          </div>
        </div>

        <div class="space-y-2">
          <USkeleton class="h-4 w-16" />
          <USkeleton class="h-20 w-full" />
        </div>
      </div>

      <UAlert
        v-else-if="scheduleErrorStatus !== undefined"
        color="error"
        variant="subtle"
        :title="scheduleErrorTitle"
      >
        <template #actions>
          <UButton
            color="error"
            variant="outline"
            :label="t('gradeSchedules.retry')"
            @click="retryLoad"
          />
        </template>
      </UAlert>

      <UAlert
        v-else-if="activityTypesError || generalSchedulesError"
        color="error"
        variant="subtle"
        :title="lookupErrorTitle"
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
          :label="t('gradeSchedules.form.generalSchedule')"
          :help="t('gradeSchedules.form.generalScheduleHint')"
          name="generalScheduleId"
        >
          <USelectMenu
            :model-value="state.generalScheduleId"
            :items="generalScheduleItems"
            value-key="id"
            :placeholder="t('gradeSchedules.form.generalSchedulePlaceholder')"
            :clear="!submitting"
            :loading="loadingGeneralSchedules"
            :disabled="loadingGeneralSchedules"
            class="w-full"
            @update:model-value="onGeneralScheduleSelect"
          >
            <template #item-label="{ item }">
              <div class="flex min-w-0 items-center gap-2">
                <span
                  class="block size-2 shrink-0 rounded-full border border-default"
                  :style="{ backgroundColor: item.color }"
                />
                <span class="truncate">{{ item.label }}</span>
              </div>
            </template>
          </USelectMenu>
        </UFormField>

        <USeparator />

        <UFormField
          :label="t('gradeSchedules.form.activityType')"
          name="scheduleActivityTypeId"
          required
        >
          <USelect
            v-model="state.scheduleActivityTypeId"
            :items="activityTypeItems"
            :placeholder="t('gradeSchedules.form.activityTypePlaceholder')"
            class="w-full"
          />
        </UFormField>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-end">
          <UFormField
            :label="t('gradeSchedules.form.name')"
            name="name"
            required
          >
            <UInput
              v-model="state.name"
              :placeholder="t('gradeSchedules.form.namePlaceholder')"
              class="w-full"
            />
          </UFormField>

          <UFormField name="isAttendanceCheck" class="sm:pb-1.5">
            <USwitch
              v-model="state.isAttendanceCheck"
              :label="t('gradeSchedules.form.isAttendanceCheck')"
            />
          </UFormField>
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <UFormField
            :label="t('gradeSchedules.form.startDate')"
            name="startDate"
            required
          >
            <UInputDate
              v-model="state.startDate"
              class="w-full"
            >
              <template #trailing>
                <UPopover v-model:open="startDatePickerOpen">
                  <UButton
                    icon="i-lucide-calendar"
                    color="neutral"
                    variant="ghost"
                    size="xs"
                    type="button"
                    :disabled="submitting"
                    :aria-label="t('gradeSchedules.form.openDatePicker')"
                  />
                  <template #content>
                    <UCalendar
                      v-model="state.startDate"
                      class="p-2"
                      @update:model-value="startDatePickerOpen = false"
                    />
                  </template>
                </UPopover>
              </template>
            </UInputDate>
          </UFormField>

          <UFormField
            :label="t('gradeSchedules.form.startTime')"
            name="startTime"
            required
          >
            <UInputTime
              v-model="state.startTime"
              class="w-full"
            />
          </UFormField>
        </div>

        <UFormField name="hasEnd">
          <USwitch
            v-model="state.hasEnd"
            :label="t('gradeSchedules.form.hasEnd')"
          />
        </UFormField>

        <div
          v-if="state.hasEnd"
          class="grid grid-cols-1 gap-4 sm:grid-cols-2"
        >
          <UFormField
            :label="t('gradeSchedules.form.endDate')"
            name="endDate"
            required
          >
            <UInputDate
              v-model="state.endDate"
              class="w-full"
            >
              <template #trailing>
                <UPopover v-model:open="endDatePickerOpen">
                  <UButton
                    icon="i-lucide-calendar"
                    color="neutral"
                    variant="ghost"
                    size="xs"
                    type="button"
                    :disabled="submitting"
                    :aria-label="t('gradeSchedules.form.openDatePicker')"
                  />
                  <template #content>
                    <UCalendar
                      v-model="state.endDate"
                      class="p-2"
                      @update:model-value="endDatePickerOpen = false"
                    />
                  </template>
                </UPopover>
              </template>
            </UInputDate>
          </UFormField>

          <UFormField
            :label="t('gradeSchedules.form.endTime')"
            name="endTime"
            required
          >
            <UInputTime
              v-model="state.endTime"
              class="w-full"
            />
          </UFormField>
        </div>

        <UFormField
          :label="t('gradeSchedules.form.detail')"
          name="detail"
        >
          <UTextarea
            v-model="state.detail"
            :placeholder="t('gradeSchedules.form.detailPlaceholder')"
            :rows="3"
            class="w-full"
          />
        </UFormField>

        <AuditTrail
          v-if="isEdit && currentSchedule"
          :created-at="currentSchedule.created_at"
          :created-by="currentSchedule.created_by"
          :created-by-name="currentSchedule.created_by_name"
          :updated-at="currentSchedule.updated_at"
          :updated-by="currentSchedule.updated_by"
          :updated-by-name="currentSchedule.updated_by_name"
        />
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
          :label="submitLabel"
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

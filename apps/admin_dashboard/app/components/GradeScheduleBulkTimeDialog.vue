<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import type { Time } from '@internationalized/date'
import {
  bulkUpdateGradeScheduleTimes,
  listScheduleActivityTypes,
  type ScheduleActivityTypeResponse
} from '~/generated-client'
import { scheduleColorValue } from '~/utils/general-schedule'

const props = defineProps<{
  studyYearCode: string
  gradeCode: string
}>()

const emit = defineEmits<{
  updated: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const NOT_FOUND_STATUS = 404
const READONLY_STATUS = 409
const INVALID_PERIOD_STATUS = 422

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const activityTypes = ref<ScheduleActivityTypeResponse[]>([])
const activityTypesStatus = ref<'pending' | 'success' | 'error'>('pending')

const state = shallowReactive({
  scheduleActivityTypeId: '',
  startTime: undefined as Time | undefined,
  endMode: 'keep' as 'keep' | 'update',
  endTime: undefined as Time | undefined
})

const activityTypeItems = computed(() => activityTypes.value
  .filter(activityType => activityType.is_active)
  .map(activityType => ({
    id: activityType.id,
    label: `${activityType.code} - ${activityType.name}`,
    color: scheduleColorValue(activityType.color)
  })))

const endModeItems = computed(() => [
  {
    label: t('gradeSchedules.bulkTime.endMode.keep'),
    value: 'keep'
  },
  {
    label: t('gradeSchedules.bulkTime.endMode.update'),
    value: 'update'
  }
])

const startTimeRequired = z.custom<Time>(
  value => value !== undefined && value !== null,
  { message: t('gradeSchedules.bulkTime.validation.startTimeRequired') }
)

const schema = computed(() => z.object({
  scheduleActivityTypeId: z.string()
    .min(1, t('gradeSchedules.bulkTime.validation.activityTypeRequired')),
  startTime: startTimeRequired,
  endMode: z.enum(['keep', 'update']),
  endTime: z.custom<Time | undefined>().optional()
}))

type Schema = z.output<typeof schema.value>

const canSubmit = computed(
  () => !submitting.value && activityTypesStatus.value === 'success'
)

function formatTime(time: Time): string {
  return [
    String(time.hour).padStart(2, '0'),
    String(time.minute).padStart(2, '0'),
    String(time.second).padStart(2, '0')
  ].join(':')
}

function reset(): void {
  state.scheduleActivityTypeId = ''
  state.startTime = undefined
  state.endMode = 'keep'
  state.endTime = undefined
}

function clearEndTime(): void {
  state.endTime = undefined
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
    activityTypes.value = result.items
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
    const keepEndAt = event.data.endMode === 'keep'
    const hasEndTime = event.data.endTime !== undefined
      && event.data.endTime !== null
    const endTime = keepEndAt || !hasEndTime
      ? null
      : formatTime(event.data.endTime as Time)

    const result = await bulkUpdateGradeScheduleTimes({
      path: {
        study_year_code: props.studyYearCode,
        grade_code: props.gradeCode
      },
      body: {
        schedule_activity_type_id: event.data.scheduleActivityTypeId,
        start_time: formatTime(event.data.startTime),
        keep_end_at: keepEndAt,
        end_time: endTime
      }
    })

    toast.add({
      title: t('gradeSchedules.bulkTime.success', {
        count: result.updated
      }),
      color: 'success'
    })
    emit('updated')
    open.value = false
  } catch (error) {
    const status = errorStatus(error)

    let description: string | undefined
    if (status === NOT_FOUND_STATUS) {
      description = t('gradeSchedules.bulkTime.notFound')
    } else if (status === READONLY_STATUS) {
      description = t('gradeSchedules.bulkTime.readonly')
    } else if (status === INVALID_PERIOD_STATUS) {
      description = t('gradeSchedules.bulkTime.periodInvalid')
    }

    toast.add({
      title: t('gradeSchedules.bulkTime.failed'),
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
    :title="t('gradeSchedules.bulkTime.title')"
    :dismissible="!submitting"
  >
    <template #body>
      <div
        v-if="activityTypesStatus === 'pending'"
        class="space-y-4"
      >
        <div class="space-y-2">
          <USkeleton class="h-4 w-24" />
          <USkeleton class="h-8 w-full" />
        </div>
        <div class="space-y-2">
          <USkeleton class="h-4 w-24" />
          <USkeleton class="h-8 w-full" />
        </div>
        <div class="space-y-2">
          <USkeleton class="h-4 w-40" />
          <USkeleton class="h-8 w-full" />
        </div>
        <div class="space-y-2">
          <USkeleton class="h-4 w-24" />
          <USkeleton class="h-8 w-full" />
        </div>
      </div>

      <UAlert
        v-else-if="activityTypesStatus === 'error'"
        color="error"
        variant="subtle"
        :title="t('gradeSchedules.bulkTime.activityTypesLoadError')"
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
          :label="t('gradeSchedules.bulkTime.activityType')"
          name="scheduleActivityTypeId"
          required
        >
          <USelectMenu
            v-model="state.scheduleActivityTypeId"
            :items="activityTypeItems"
            value-key="id"
            :placeholder="t('gradeSchedules.bulkTime.activityTypePlaceholder')"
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

        <UFormField
          :label="t('gradeSchedules.bulkTime.startTime')"
          name="startTime"
          required
        >
          <UInputTime
            v-model="state.startTime"
            class="w-full"
          />
        </UFormField>

        <UFormField
          :label="t('gradeSchedules.bulkTime.endModeLabel')"
          name="endMode"
        >
          <URadioGroup
            v-model="state.endMode"
            :items="endModeItems"
          />
        </UFormField>

        <div
          v-if="state.endMode === 'update'"
          class="space-y-2"
        >
          <UFormField
            :label="t('gradeSchedules.bulkTime.endTime')"
            name="endTime"
          >
            <UInputTime
              v-model="state.endTime"
              class="w-full"
            >
              <template #trailing>
                <UButton
                  v-if="state.endTime !== undefined && state.endTime !== null"
                  icon="i-lucide-x"
                  color="neutral"
                  variant="ghost"
                  size="xs"
                  type="button"
                  :disabled="submitting"
                  :aria-label="t('gradeSchedules.bulkTime.clearEndTime')"
                  @click="clearEndTime"
                />
              </template>
            </UInputTime>
          </UFormField>
          <p class="text-xs text-muted">
            {{ t('gradeSchedules.bulkTime.endDateTimeHint') }}
          </p>
        </div>

        <p class="text-xs text-dimmed">
          {{ t('gradeSchedules.bulkTime.note') }}
        </p>
      </UForm>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('gradeSchedules.bulkTime.cancel')"
          color="neutral"
          variant="subtle"
          :disabled="submitting"
          @click="open = false"
        />
        <UButton
          :label="t('gradeSchedules.bulkTime.submit')"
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

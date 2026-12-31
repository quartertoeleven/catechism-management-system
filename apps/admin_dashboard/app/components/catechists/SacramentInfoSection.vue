<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import type { DateValue } from '@internationalized/date'
import type { CatechistSacramentInfo } from '~/types/catechist-profile'
import {
  catechistDateKey,
  formatCatechistDate,
  parseCatechistDate
} from '~/utils/catechist'

const props = defineProps<{
  sacraments: CatechistSacramentInfo
}>()

const emit = defineEmits<{
  save: [value: CatechistSacramentInfo, done: (success: boolean) => void]
}>()

const { t } = useI18n()

const formId = 'catechist-sacrament-info-form'

interface SacramentFormState {
  baptismDate: DateValue | undefined
  confirmationDate: DateValue | undefined
  catechismGraduationDate: DateValue | undefined
  catechistPromiseDate: DateValue | undefined
}

const editing = ref(false)
const submitting = ref(false)
const baptismDatePickerOpen = ref(false)
const confirmationDatePickerOpen = ref(false)
const catechismGraduationDatePickerOpen = ref(false)
const catechistPromiseDatePickerOpen = ref(false)

function createFormState(
  sacraments: CatechistSacramentInfo
): SacramentFormState {
  return {
    baptismDate: parseCatechistDate(sacraments.baptismDate),
    confirmationDate: parseCatechistDate(sacraments.confirmationDate),
    catechismGraduationDate: parseCatechistDate(
      sacraments.catechismGraduationDate
    ),
    catechistPromiseDate: parseCatechistDate(sacraments.catechistPromiseDate)
  }
}

const draft = shallowReactive(createFormState(props.sacraments))

const schema = computed(() => z.object({
  baptismDate: z.custom<DateValue | undefined>(() => true),
  confirmationDate: z.custom<DateValue | undefined>(() => true),
  catechismGraduationDate: z.custom<DateValue | undefined>(() => true),
  catechistPromiseDate: z.custom<DateValue | undefined>(() => true)
}))

type Schema = z.output<typeof schema.value>

const readOnlyFields = computed(() => [
  {
    label: t('dictionary.catechists.profile.sacraments.fields.baptismDate'),
    value: formatCatechistDate(props.sacraments.baptismDate)
  },
  {
    label: t('dictionary.catechists.profile.sacraments.fields.confirmationDate'),
    value: formatCatechistDate(props.sacraments.confirmationDate)
  },
  {
    label: t('dictionary.catechists.profile.sacraments.fields.catechismGraduationDate'),
    value: formatCatechistDate(props.sacraments.catechismGraduationDate)
  },
  {
    label: t('dictionary.catechists.profile.sacraments.fields.catechistPromiseDate'),
    value: formatCatechistDate(props.sacraments.catechistPromiseDate)
  }
])

function setPickerOpen(open: boolean): void {
  baptismDatePickerOpen.value = open
  confirmationDatePickerOpen.value = open
  catechismGraduationDatePickerOpen.value = open
  catechistPromiseDatePickerOpen.value = open
}

function startEditing(): void {
  Object.assign(draft, createFormState(props.sacraments))
  setPickerOpen(false)
  editing.value = true
}

function cancelEditing(): void {
  setPickerOpen(false)
  editing.value = false
}

function onSubmit(_event: FormSubmitEvent<Schema>): void {
  if (submitting.value) {
    return
  }

  setPickerOpen(false)
  submitting.value = true
  emit(
    'save',
    {
      baptismDate: catechistDateKey(draft.baptismDate),
      confirmationDate: catechistDateKey(draft.confirmationDate),
      catechismGraduationDate: catechistDateKey(draft.catechismGraduationDate),
      catechistPromiseDate: catechistDateKey(draft.catechistPromiseDate)
    },
    (success) => {
      submitting.value = false
      if (success) {
        editing.value = false
      }
    }
  )
}
</script>

<template>
  <section class="space-y-4">
    <div class="flex items-center justify-between gap-4">
      <span class="flex min-w-0 items-center gap-2">
        <UIcon
          name="i-lucide-calendar-heart"
          class="size-4 shrink-0 text-muted"
        />
        <span class="truncate text-base font-semibold text-highlighted">
          {{ t('dictionary.catechists.profile.sacraments.title') }}
        </span>
      </span>

      <div
        v-if="editing"
        class="flex shrink-0 items-center gap-2"
      >
        <UButton
          :label="t('dictionary.catechists.profile.cancel')"
          color="neutral"
          variant="subtle"
          size="sm"
          :disabled="submitting"
          @click="cancelEditing"
        />
        <UButton
          :label="t('dictionary.catechists.profile.save')"
          color="primary"
          variant="solid"
          size="sm"
          type="submit"
          :form="formId"
          :loading="submitting"
          :disabled="submitting"
        />
      </div>
      <UButton
        v-else
        :label="t('dictionary.catechists.profile.edit')"
        icon="i-lucide-pencil"
        color="neutral"
        variant="subtle"
        size="sm"
        class="shrink-0"
        @click="startEditing"
      />
    </div>

    <UPageCard variant="subtle">
      <UForm
        v-if="editing"
        :id="formId"
        :schema="schema"
        :state="draft"
        class="grid gap-4 sm:grid-cols-2"
        @submit="onSubmit"
      >
        <UFormField
          :label="t('dictionary.catechists.profile.sacraments.fields.baptismDate')"
          name="baptismDate"
        >
          <UInputDate
            v-model="draft.baptismDate"
            class="w-full"
          >
            <template #trailing>
              <UPopover v-model:open="baptismDatePickerOpen">
                <UButton
                  icon="i-lucide-calendar"
                  color="neutral"
                  variant="ghost"
                  size="xs"
                  type="button"
                  :aria-label="t('dictionary.catechists.profile.openDatePicker')"
                />
                <template #content>
                  <UCalendar
                    v-model="draft.baptismDate"
                    class="p-2"
                    @update:model-value="baptismDatePickerOpen = false"
                  />
                </template>
              </UPopover>
            </template>
          </UInputDate>
        </UFormField>

        <UFormField
          :label="t('dictionary.catechists.profile.sacraments.fields.confirmationDate')"
          name="confirmationDate"
        >
          <UInputDate
            v-model="draft.confirmationDate"
            class="w-full"
          >
            <template #trailing>
              <UPopover v-model:open="confirmationDatePickerOpen">
                <UButton
                  icon="i-lucide-calendar"
                  color="neutral"
                  variant="ghost"
                  size="xs"
                  type="button"
                  :aria-label="t('dictionary.catechists.profile.openDatePicker')"
                />
                <template #content>
                  <UCalendar
                    v-model="draft.confirmationDate"
                    class="p-2"
                    @update:model-value="confirmationDatePickerOpen = false"
                  />
                </template>
              </UPopover>
            </template>
          </UInputDate>
        </UFormField>

        <UFormField
          :label="t('dictionary.catechists.profile.sacraments.fields.catechismGraduationDate')"
          name="catechismGraduationDate"
        >
          <UInputDate
            v-model="draft.catechismGraduationDate"
            class="w-full"
          >
            <template #trailing>
              <UPopover v-model:open="catechismGraduationDatePickerOpen">
                <UButton
                  icon="i-lucide-calendar"
                  color="neutral"
                  variant="ghost"
                  size="xs"
                  type="button"
                  :aria-label="t('dictionary.catechists.profile.openDatePicker')"
                />
                <template #content>
                  <UCalendar
                    v-model="draft.catechismGraduationDate"
                    class="p-2"
                    @update:model-value="catechismGraduationDatePickerOpen = false"
                  />
                </template>
              </UPopover>
            </template>
          </UInputDate>
        </UFormField>

        <UFormField
          :label="t('dictionary.catechists.profile.sacraments.fields.catechistPromiseDate')"
          name="catechistPromiseDate"
        >
          <UInputDate
            v-model="draft.catechistPromiseDate"
            class="w-full"
          >
            <template #trailing>
              <UPopover v-model:open="catechistPromiseDatePickerOpen">
                <UButton
                  icon="i-lucide-calendar"
                  color="neutral"
                  variant="ghost"
                  size="xs"
                  type="button"
                  :aria-label="t('dictionary.catechists.profile.openDatePicker')"
                />
                <template #content>
                  <UCalendar
                    v-model="draft.catechistPromiseDate"
                    class="p-2"
                    @update:model-value="catechistPromiseDatePickerOpen = false"
                  />
                </template>
              </UPopover>
            </template>
          </UInputDate>
        </UFormField>
      </UForm>

      <dl
        v-else
        class="grid gap-4 sm:grid-cols-2"
      >
        <div
          v-for="field in readOnlyFields"
          :key="field.label"
          class="min-w-0"
        >
          <dt class="text-xs font-medium text-muted">
            {{ field.label }}
          </dt>
          <dd
            class="mt-1 text-sm break-words"
            :class="field.value ? 'text-highlighted' : 'text-muted'"
          >
            {{ field.value || t('dictionary.catechists.profile.notUpdated') }}
          </dd>
        </div>
      </dl>
    </UPageCard>
  </section>
</template>

<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent } from '@nuxt/ui'
import {
  createGrade,
  updateGrade,
  type GradeResponse
} from '~/generated-client'
import {
  GRADE_CODE_PATTERN,
  GRADE_NAME_MAX_LENGTH,
  gradeCodeSuffix,
  gradeCodeSuffixMaxLength
} from '~/utils/grade'

const props = defineProps<{
  studyYearCode: string
  grade: GradeResponse | null
}>()

const emit = defineEmits<{
  saved: []
}>()

const open = defineModel<boolean>('open', { required: true })

const { t } = useI18n()
const toast = useToast()

const CONFLICT_STATUS = 409
const NOT_FOUND_STATUS = 404
const UNPROCESSABLE_STATUS = 422

const formRef = ref<{ submit: () => Promise<void> }>()
const submitting = ref(false)
const serverCodeError = ref<string>()

const isEdit = computed(() => props.grade !== null)

const state = reactive({
  code: '',
  name: '',
  leaderCatechistId: null as string | null,
  viceLeaderCatechistId: null as string | null,
  secretaryCatechistId: null as string | null,
  treasurerCatechistId: null as string | null
})

const suffixMaxLength = computed(() => gradeCodeSuffixMaxLength(props.studyYearCode))

function requiredCatechistField(message: string) {
  return z.string()
    .nullable()
    .refine(value => value !== null && value.length > 0, { message })
    .transform(value => value ?? '')
}

const schema = computed(() => z.object({
  code: isEdit.value
    ? z.string()
    : z.string()
        .trim()
        .min(1, t('grades.form.validation.codeRequired'))
        .max(
          suffixMaxLength.value,
          t('grades.form.validation.codeMax', {
            max: suffixMaxLength.value
          })
        )
        .regex(
          GRADE_CODE_PATTERN,
          t('grades.form.validation.codeInvalid')
        )
        .transform(value => value.toUpperCase()),
  name: z.string()
    .trim()
    .min(1, t('grades.form.validation.nameRequired'))
    .max(
      GRADE_NAME_MAX_LENGTH,
      t('grades.form.validation.nameMax', {
        max: GRADE_NAME_MAX_LENGTH
      })
    ),
  leaderCatechistId: requiredCatechistField(
    t('grades.form.validation.leaderRequired')
  ),
  viceLeaderCatechistId: requiredCatechistField(
    t('grades.form.validation.viceLeaderRequired')
  ),
  secretaryCatechistId: z.string().nullable(),
  treasurerCatechistId: z.string().nullable()
}))

type Schema = z.output<typeof schema.value>

function selectedCatechistSeed(
  id: string | null | undefined,
  fullName: string | null | undefined
): { id: string, full_name: string | null } | null {
  if (!id) {
    return null
  }
  return {
    id,
    full_name: fullName ?? null
  }
}

const selectedLeaderCatechist = computed(() => selectedCatechistSeed(
  props.grade?.leader_catechist_id,
  props.grade?.leader_catechist_name
))

const selectedViceLeaderCatechist = computed(() => selectedCatechistSeed(
  props.grade?.vice_leader_catechist_id,
  props.grade?.vice_leader_catechist_name
))

const selectedSecretaryCatechist = computed(() => selectedCatechistSeed(
  props.grade?.secretary_catechist_id,
  props.grade?.secretary_catechist_name
))

const selectedTreasurerCatechist = computed(() => selectedCatechistSeed(
  props.grade?.treasurer_catechist_id,
  props.grade?.treasurer_catechist_name
))

const canSubmit = computed(() => !submitting.value)

const title = computed(() => isEdit.value
  ? t('grades.form.editTitle')
  : t('grades.form.title'))

const description = computed(() => isEdit.value
  ? t('grades.form.editDescription')
  : t('grades.form.description'))

const submitLabel = computed(() => isEdit.value
  ? t('grades.form.save')
  : t('grades.form.submit'))

function resetForm(): void {
  state.code = ''
  state.name = ''
  state.leaderCatechistId = null
  state.viceLeaderCatechistId = null
  state.secretaryCatechistId = null
  state.treasurerCatechistId = null
  serverCodeError.value = undefined
}

function fillForm(value: GradeResponse): void {
  state.code = gradeCodeSuffix(value.code, props.studyYearCode)
  state.name = value.name
  state.leaderCatechistId = value.leader_catechist_id
  state.viceLeaderCatechistId = value.vice_leader_catechist_id
  state.secretaryCatechistId = value.secretary_catechist_id
  state.treasurerCatechistId = value.treasurer_catechist_id
}

watch(open, (isOpen) => {
  if (!isOpen) {
    return
  }
  resetForm()
  if (props.grade !== null) {
    fillForm(props.grade)
  }
})

watch(() => state.code, (value) => {
  const normalized = value.toUpperCase()
  if (normalized !== value) {
    state.code = normalized
  }
  serverCodeError.value = undefined
})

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
  const { detail } = error as { detail?: unknown }
  return typeof detail === 'string' ? detail : undefined
}

async function onSubmit(event: FormSubmitEvent<Schema>): Promise<void> {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true
  serverCodeError.value = undefined

  try {
    if (isEdit.value && props.grade !== null) {
      const updated = await updateGrade({
        path: {
          study_year_code: props.studyYearCode,
          grade_code: props.grade.code
        },
        body: {
          name: event.data.name,
          leader_catechist_id: event.data.leaderCatechistId,
          vice_leader_catechist_id: event.data.viceLeaderCatechistId,
          secretary_catechist_id: event.data.secretaryCatechistId,
          treasurer_catechist_id: event.data.treasurerCatechistId
        }
      })

      toast.add({
        title: t('grades.form.updateSuccessTitle'),
        description: t('grades.form.updateSuccess', { name: updated.name }),
        color: 'success'
      })
    } else {
      const created = await createGrade({
        path: { study_year_code: props.studyYearCode },
        body: {
          code: event.data.code,
          name: event.data.name,
          leader_catechist_id: event.data.leaderCatechistId,
          vice_leader_catechist_id: event.data.viceLeaderCatechistId,
          secretary_catechist_id: event.data.secretaryCatechistId,
          treasurer_catechist_id: event.data.treasurerCatechistId
        }
      })

      toast.add({
        title: t('grades.form.successTitle'),
        description: t('grades.form.success', { name: created.name }),
        color: 'success'
      })
    }

    open.value = false
    emit('saved')
  } catch (error) {
    const status = errorStatus(error)
    const detail = errorDetail(error)

    if (!isEdit.value && status === CONFLICT_STATUS && detail !== 'study_year_readonly') {
      serverCodeError.value = t('grades.form.duplicateCode')
      return
    }

    let description: string | undefined
    if (status === CONFLICT_STATUS) {
      description = isEdit.value
        ? t('grades.form.updateReadonly')
        : t('grades.form.readonly')
    } else if (status === NOT_FOUND_STATUS) {
      description = isEdit.value
        ? t('grades.form.updateNotFound')
        : t('grades.form.notFound')
    } else if (!isEdit.value && status === UNPROCESSABLE_STATUS) {
      description = t('grades.form.codeTooLong')
    }

    toast.add({
      title: isEdit.value
        ? t('grades.form.updateError')
        : t('grades.form.error'),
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
      <div class="space-y-4">
        <UForm
          ref="formRef"
          :schema="schema"
          :state="state"
          :disabled="submitting"
          class="space-y-4"
          @submit="onSubmit"
        >
          <UFormField
            :label="t('grades.form.code')"
            name="code"
            required
            :error="serverCodeError"
          >
            <UFieldGroup class="flex w-full">
              <span class="inline-flex shrink-0 items-center rounded-s-md bg-elevated px-2.5 py-1.5 font-mono text-base/5 text-muted ring ring-inset ring-accented">
                {{ studyYearCode }}-
              </span>
              <UInput
                v-model="state.code"
                :placeholder="t('grades.form.codePlaceholder')"
                class="w-full flex-1"
                :disabled="isEdit"
              />
            </UFieldGroup>
          </UFormField>

          <UFormField
            :label="t('grades.form.name')"
            name="name"
            required
          >
            <UInput
              v-model="state.name"
              :placeholder="t('grades.form.namePlaceholder')"
              class="w-full"
            />
          </UFormField>

          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <UFormField
              :label="t('grades.form.leader')"
              name="leaderCatechistId"
              required
            >
              <CatechistPicker
                v-model="state.leaderCatechistId"
                :selected-catechist="selectedLeaderCatechist"
                :placeholder="t('grades.form.catechistPlaceholder')"
              />
            </UFormField>

            <UFormField
              :label="t('grades.form.viceLeader')"
              name="viceLeaderCatechistId"
              required
            >
              <CatechistPicker
                v-model="state.viceLeaderCatechistId"
                :selected-catechist="selectedViceLeaderCatechist"
                :placeholder="t('grades.form.catechistPlaceholder')"
              />
            </UFormField>

            <UFormField
              :label="t('grades.form.secretary')"
              name="secretaryCatechistId"
            >
              <CatechistPicker
                v-model="state.secretaryCatechistId"
                :selected-catechist="selectedSecretaryCatechist"
                :placeholder="t('grades.form.catechistPlaceholder')"
              />
            </UFormField>

            <UFormField
              :label="t('grades.form.treasurer')"
              name="treasurerCatechistId"
            >
              <CatechistPicker
                v-model="state.treasurerCatechistId"
                :selected-catechist="selectedTreasurerCatechist"
                :placeholder="t('grades.form.catechistPlaceholder')"
              />
            </UFormField>
          </div>
        </UForm>

        <AuditTrail
          v-if="isEdit && grade"
          :created-at="grade.created_at"
          :created-by="grade.created_by"
          :created-by-name="grade.created_by_name"
          :updated-at="grade.updated_at"
          :updated-by="grade.updated_by"
          :updated-by-name="grade.updated_by_name"
        />
      </div>
    </template>

    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton
          :label="t('grades.form.cancel')"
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

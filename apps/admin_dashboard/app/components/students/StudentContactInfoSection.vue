<script setup lang="ts">
import * as z from 'zod'
import type { FormSubmitEvent, TableColumn } from '@nuxt/ui'
import ContactEntriesEditor from '~/components/students/ContactEntriesEditor.vue'
import type {
  ParentGuardianLink,
  StudentContactEntry,
  StudentContactInfo,
  StudentContactTypeOption
} from '~/types/student-profile'
import { parentGuardianLabel } from '~/utils/parent-guardian'
import { STUDENT_ADDRESS_MAX_LENGTH } from '~/utils/student-constants'
import { createStudentContactsSchema } from '~/utils/student-contact-form'

interface GuardianContactRow extends StudentContactEntry {
  guardianName: string
  relationName: string
}

const props = defineProps<{
  contactInfo: StudentContactInfo
  contactTypes: StudentContactTypeOption[]
  parentGuardians: ParentGuardianLink[]
}>()

const emit = defineEmits<{
  save: [value: StudentContactInfo, done: (success: boolean) => void]
}>()

const { t } = useI18n()

const UBadge = resolveComponent('UBadge')
const UIcon = resolveComponent('UIcon')

const formId = 'student-contact-info-form'

const editing = ref(false)
const submitting = ref(false)

const draft = reactive<StudentContactInfo>({
  address1: props.contactInfo.address1,
  address2: props.contactInfo.address2,
  contacts: props.contactInfo.contacts.map(contact => ({ ...contact }))
})

const contactTypeById = computed(() => new Map(
  props.contactTypes.map(contactType => [contactType.id, contactType])
))

const schema = computed(() => z.object({
  address1: z.string()
    .trim()
    .max(
      STUDENT_ADDRESS_MAX_LENGTH,
      t('dictionary.students.profile.contact.validation.addressMax', {
        max: STUDENT_ADDRESS_MAX_LENGTH
      })
    ),
  address2: z.string()
    .trim()
    .max(
      STUDENT_ADDRESS_MAX_LENGTH,
      t('dictionary.students.profile.contact.validation.addressMax', {
        max: STUDENT_ADDRESS_MAX_LENGTH
      })
    ),
  contacts: createStudentContactsSchema(t, () => props.contactTypes)
}))

type Schema = z.output<typeof schema.value>

const sortedContacts = computed(() => {
  return [...props.contactInfo.contacts].sort(
    (left, right) => Number(right.isPrimary) - Number(left.isPrimary)
  )
})

const sortedGuardianContacts = computed<GuardianContactRow[]>(() => {
  return props.parentGuardians.flatMap(link => (
    [...link.parentGuardian.contacts]
      .sort((left, right) => Number(right.isPrimary) - Number(left.isPrimary))
      .map(contact => ({
        ...contact,
        key: `${link.id}-${contact.key}`,
        guardianName: parentGuardianLabel(link.parentGuardian),
        relationName: link.relation.name
      }))
  ))
})

const contactColumns = computed<TableColumn<StudentContactEntry>[]>(() => [
  {
    id: 'type',
    header: t('dictionary.students.profile.contact.columns.type'),
    cell: ({ row }) => h('div', { class: 'flex items-center gap-2' }, [
      h(UIcon, {
        name: contactTypeIcon(row.original.contactTypeId),
        class: 'size-4 shrink-0 text-muted'
      }),
      h(
        'span',
        { class: 'text-sm text-highlighted' },
        contactTypeName(row.original.contactTypeId)
      )
    ])
  },
  {
    accessorKey: 'value',
    header: t('dictionary.students.profile.contact.columns.value'),
    cell: ({ row }) => h(
      'span',
      { class: 'text-sm font-medium break-all text-highlighted' },
      row.original.value
    )
  },
  {
    accessorKey: 'note',
    header: t('dictionary.students.profile.contact.columns.note'),
    cell: ({ row }) => row.original.note.trim()
      ? h(
          'span',
          { class: 'text-sm break-words text-muted' },
          row.original.note
        )
      : h('span', { class: 'text-sm text-muted' }, '—')
  },
  {
    accessorKey: 'isPrimary',
    header: t('dictionary.students.profile.contact.columns.primary'),
    meta: {
      class: {
        th: 'w-24',
        td: 'w-24'
      }
    },
    cell: ({ row }) => row.original.isPrimary
      ? h(
          UBadge,
          {
            color: 'primary',
            variant: 'subtle',
            size: 'sm'
          },
          () => t('dictionary.students.profile.contact.primary')
        )
      : h('span', { class: 'text-sm text-muted' }, '—')
  }
])

const guardianContactColumns = computed<TableColumn<GuardianContactRow>[]>(() => [
  {
    id: 'guardian',
    header: t('dictionary.parentGuardians.section.title'),
    cell: ({ row }) => h('div', { class: 'flex flex-wrap items-center gap-2' }, [
      h(
        UBadge,
        {
          color: 'primary',
          variant: 'subtle',
          size: 'sm'
        },
        () => row.original.relationName
      ),
      h(
        'span',
        { class: 'text-sm font-medium break-words text-highlighted' },
        row.original.guardianName
      )
    ])
  },
  {
    id: 'type',
    header: t('dictionary.students.profile.contact.columns.type'),
    cell: ({ row }) => h('div', { class: 'flex items-center gap-2' }, [
      h(UIcon, {
        name: contactTypeIcon(row.original.contactTypeId),
        class: 'size-4 shrink-0 text-muted'
      }),
      h(
        'span',
        { class: 'text-sm text-highlighted' },
        contactTypeName(row.original.contactTypeId)
      )
    ])
  },
  {
    accessorKey: 'value',
    header: t('dictionary.students.profile.contact.columns.value'),
    cell: ({ row }) => h(
      'span',
      { class: 'text-sm font-medium break-all text-highlighted' },
      row.original.value
    )
  },
  {
    accessorKey: 'note',
    header: t('dictionary.students.profile.contact.columns.note'),
    cell: ({ row }) => row.original.note.trim()
      ? h(
          'span',
          { class: 'text-sm break-words text-muted' },
          row.original.note
        )
      : h('span', { class: 'text-sm text-muted' }, '—')
  },
  {
    accessorKey: 'isPrimary',
    header: t('dictionary.students.profile.contact.columns.primary'),
    meta: {
      class: {
        th: 'w-24',
        td: 'w-24'
      }
    },
    cell: ({ row }) => row.original.isPrimary
      ? h(
          UBadge,
          {
            color: 'primary',
            variant: 'subtle',
            size: 'sm'
          },
          () => t('dictionary.students.profile.contact.primary')
        )
      : h('span', { class: 'text-sm text-muted' }, '—')
  }
])

function contactTypeName(contactTypeId: string): string {
  return contactTypeById.value.get(contactTypeId)?.name
    ?? t('dictionary.students.profile.contact.unknownType')
}

function contactTypeIcon(contactTypeId: string): string {
  return contactTypeById.value.get(contactTypeId)?.iconName
    ?? 'i-lucide-contact'
}

function startEditing(): void {
  draft.address1 = props.contactInfo.address1
  draft.address2 = props.contactInfo.address2
  draft.contacts = props.contactInfo.contacts.map(contact => ({ ...contact }))
  editing.value = true
}

function cancelEditing(): void {
  editing.value = false
}

function onSubmit(_event: FormSubmitEvent<Schema>): void {
  if (submitting.value) {
    return
  }

  const contacts = draft.contacts.map(contact => ({
    ...contact,
    value: contact.value.trim(),
    note: contact.note.trim()
  }))

  if (contacts.length > 0 && !contacts.some(contact => contact.isPrimary)) {
    contacts[0]!.isPrimary = true
  }

  submitting.value = true
  emit(
    'save',
    {
      address1: draft.address1.trim(),
      address2: draft.address2.trim(),
      contacts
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
          name="i-lucide-contact"
          class="size-4 shrink-0 text-muted"
        />
        <span class="truncate text-base font-semibold text-highlighted">
          {{ t('dictionary.students.profile.contact.title') }}
        </span>
      </span>

      <div
        v-if="editing"
        class="flex shrink-0 items-center gap-2"
      >
        <UButton
          :label="t('dictionary.students.profile.cancel')"
          color="neutral"
          variant="subtle"
          size="sm"
          :disabled="submitting"
          @click="cancelEditing"
        />
        <UButton
          :label="t('dictionary.students.profile.save')"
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
        :label="t('dictionary.students.profile.edit')"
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
        class="space-y-4"
        @submit="onSubmit"
      >
        <div class="grid gap-4 sm:grid-cols-2">
          <UFormField
            :label="t('dictionary.students.profile.contact.fields.address1')"
            name="address1"
          >
            <UInput
              v-model="draft.address1"
              :placeholder="t('dictionary.students.profile.contact.addressPlaceholders.address1')"
              :maxlength="STUDENT_ADDRESS_MAX_LENGTH"
              class="w-full"
            />
          </UFormField>

          <UFormField
            :label="t('dictionary.students.profile.contact.fields.address2')"
            name="address2"
          >
            <UInput
              v-model="draft.address2"
              :placeholder="t('dictionary.students.profile.contact.addressPlaceholders.address2')"
              :maxlength="STUDENT_ADDRESS_MAX_LENGTH"
              class="w-full"
            />
          </UFormField>
        </div>

        <ContactEntriesEditor
          v-model:contacts="draft.contacts"
          :contact-types="contactTypes"
          :contacts-label="t('dictionary.students.profile.contact.fields.personalContacts')"
          :disabled="submitting"
        />
      </UForm>

      <dl
        v-else
        class="space-y-4"
      >
        <div class="grid gap-4 sm:grid-cols-2">
          <div>
            <dt class="text-xs font-medium text-muted">
              {{ t('dictionary.students.profile.contact.fields.address1') }}
            </dt>
            <dd
              class="mt-1 text-sm break-words"
              :class="contactInfo.address1.trim()
                ? 'text-highlighted'
                : 'text-muted'"
            >
              {{
                contactInfo.address1.trim()
                  || t('dictionary.students.profile.emptyValue')
              }}
            </dd>
          </div>

          <div>
            <dt class="text-xs font-medium text-muted">
              {{ t('dictionary.students.profile.contact.fields.address2') }}
            </dt>
            <dd
              class="mt-1 text-sm break-words"
              :class="contactInfo.address2.trim()
                ? 'text-highlighted'
                : 'text-muted'"
            >
              {{
                contactInfo.address2.trim()
                  || t('dictionary.students.profile.emptyValue')
              }}
            </dd>
          </div>
        </div>

        <div>
          <dt class="text-xs font-medium text-muted">
            {{ t('dictionary.students.profile.contact.fields.personalContacts') }}
          </dt>
          <dd class="mt-2">
            <UTable
              :data="sortedContacts"
              :columns="contactColumns"
              :empty="t('dictionary.students.profile.contact.noContacts')"
              class="shrink-0"
              :ui="{
                base: 'table-fixed border-separate border-spacing-0',
                thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
                tbody: '[&>tr]:last:[&>td]:border-b-0',
                th: 'py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
                td: 'border-b border-default',
                separator: 'h-0'
              }"
            />
          </dd>
        </div>
      </dl>

      <div class="mt-4 border-t border-default pt-4">
        <span class="text-xs font-medium text-muted">
          {{ t('dictionary.students.profile.contact.fields.guardianContacts') }}
        </span>
        <UTable
          :data="sortedGuardianContacts"
          :columns="guardianContactColumns"
          :empty="t('dictionary.students.profile.contact.noGuardianContacts')"
          class="mt-2 shrink-0"
          :ui="{
            base: 'table-fixed border-separate border-spacing-0',
            thead: '[&>tr]:bg-elevated/50 [&>tr]:after:content-none',
            tbody: '[&>tr]:last:[&>td]:border-b-0',
            th: 'py-2 first:rounded-l-lg last:rounded-r-lg border-y border-default first:border-l last:border-r',
            td: 'border-b border-default',
            separator: 'h-0'
          }"
        />
      </div>
    </UPageCard>
  </section>
</template>

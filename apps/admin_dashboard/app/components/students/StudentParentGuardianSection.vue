<script setup lang="ts">
import type { StudentProfileResponse } from '~/generated-client'
import ParentGuardianAddDialog from '~/components/students/ParentGuardianAddDialog.vue'
import ParentGuardianChangeRelationDialog from '~/components/students/ParentGuardianChangeRelationDialog.vue'
import ParentGuardianEditDialog from '~/components/students/ParentGuardianEditDialog.vue'
import ParentGuardianRemoveDialog from '~/components/students/ParentGuardianRemoveDialog.vue'
import type {
  ParentGuardianLink,
  ParentGuardianProfile,
  ParentGuardianRelation,
  StudentContactEntry,
  StudentContactTypeOption
} from '~/types/student-profile'
import { parentGuardianLabel } from '~/utils/parent-guardian'

const props = defineProps<{
  studentCode: string
  links: ParentGuardianLink[]
  contactTypes: StudentContactTypeOption[]
  relations: ParentGuardianRelation[]
}>()

const emit = defineEmits<{
  profileUpdated: [profile: StudentProfileResponse]
  guardianUpdated: [guardian: ParentGuardianProfile]
}>()

const { t } = useI18n()

const addOpen = ref(false)
const editOpen = ref(false)
const editTarget = ref<ParentGuardianProfile | null>(null)
const changeRelationOpen = ref(false)
const changeRelationTarget = ref<ParentGuardianLink | null>(null)
const removeOpen = ref(false)
const removeTarget = ref<ParentGuardianLink | null>(null)

const contactTypeById = computed(() => new Map(
  props.contactTypes.map(contactType => [contactType.id, contactType])
))

const excludedGuardianIds = computed(() => (
  props.links.map(link => link.parentGuardian.id)
))

function contactTypeName(contactTypeId: string): string {
  return contactTypeById.value.get(contactTypeId)?.name
    ?? t('dictionary.students.profile.contact.unknownType')
}

function contactTypeIcon(contactTypeId: string): string {
  return contactTypeById.value.get(contactTypeId)?.iconName
    ?? 'i-lucide-contact'
}

function sortedContacts(contacts: StudentContactEntry[]): StudentContactEntry[] {
  return [...contacts].sort(
    (left, right) => Number(right.isPrimary) - Number(left.isPrimary)
  )
}

function openAdd(): void {
  addOpen.value = true
}

function openEdit(guardian: ParentGuardianProfile): void {
  editTarget.value = guardian
  editOpen.value = true
}

function openChangeRelation(link: ParentGuardianLink): void {
  changeRelationTarget.value = link
  changeRelationOpen.value = true
}

function openRemove(link: ParentGuardianLink): void {
  removeTarget.value = link
  removeOpen.value = true
}

function onProfileUpdated(profile: StudentProfileResponse): void {
  emit('profileUpdated', profile)
}

function onGuardianUpdated(guardian: ParentGuardianProfile): void {
  emit('guardianUpdated', guardian)
}
</script>

<template>
  <section class="space-y-4">
    <div class="flex items-center justify-between gap-4">
      <span class="flex min-w-0 items-center gap-2">
        <UIcon
          name="i-lucide-users-round"
          class="size-4 shrink-0 text-muted"
        />
        <span class="truncate text-base font-semibold text-highlighted">
          {{ t('dictionary.parentGuardians.section.title') }}
        </span>
      </span>

      <UButton
        :label="t('dictionary.parentGuardians.section.add')"
        icon="i-lucide-plus"
        color="neutral"
        variant="subtle"
        size="sm"
        class="shrink-0"
        @click="openAdd"
      />
    </div>

    <UPageCard variant="subtle">
      <div
        v-if="links.length === 0"
        class="rounded-lg border border-dashed border-default p-4 text-center text-sm text-muted"
      >
        {{ t('dictionary.parentGuardians.section.empty') }}
      </div>

      <div
        v-else
        class="space-y-3"
      >
        <article
          v-for="link in links"
          :key="link.id"
          class="space-y-3 rounded-lg border border-default p-4"
        >
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div class="min-w-0 space-y-1">
              <div class="flex flex-wrap items-center gap-2">
                <UBadge
                  color="primary"
                  variant="subtle"
                  size="sm"
                >
                  {{ link.relation.name }}
                </UBadge>
                <span class="text-base font-semibold break-words text-highlighted">
                  {{ parentGuardianLabel(link.parentGuardian) }}
                </span>
              </div>
            </div>

            <div class="flex flex-wrap items-center gap-2">
              <UButton
                :label="t('dictionary.parentGuardians.actions.changeRelation')"
                icon="i-lucide-arrow-left-right"
                color="neutral"
                variant="subtle"
                size="xs"
                @click="openChangeRelation(link)"
              />
              <UButton
                :label="t('dictionary.parentGuardians.actions.edit')"
                icon="i-lucide-pencil"
                color="neutral"
                variant="subtle"
                size="xs"
                @click="openEdit(link.parentGuardian)"
              />
              <UButton
                :label="t('dictionary.parentGuardians.actions.remove')"
                icon="i-lucide-unlink"
                color="error"
                variant="subtle"
                size="xs"
                @click="openRemove(link)"
              />
            </div>
          </div>

          <dl class="grid gap-4 sm:grid-cols-2">
            <div>
              <dt class="text-xs font-medium text-muted">
                {{ t('dictionary.parentGuardians.form.fields.job') }}
              </dt>
              <dd
                class="mt-1 text-sm break-words"
                :class="link.parentGuardian.job.trim()
                  ? 'text-highlighted'
                  : 'text-muted'"
              >
                {{
                  link.parentGuardian.job.trim()
                    || t('dictionary.students.profile.emptyValue')
                }}
              </dd>
            </div>

            <div>
              <dt class="text-xs font-medium text-muted">
                {{ t('dictionary.parentGuardians.form.fields.note') }}
              </dt>
              <dd
                class="mt-1 text-sm break-words whitespace-pre-line"
                :class="link.parentGuardian.note.trim()
                  ? 'text-highlighted'
                  : 'text-muted'"
              >
                {{
                  link.parentGuardian.note.trim()
                    || t('dictionary.students.profile.emptyValue')
                }}
              </dd>
            </div>
          </dl>

          <div>
            <span class="text-xs font-medium text-muted">
              {{ t('dictionary.students.profile.contact.fields.contacts') }}
            </span>
            <ul
              v-if="link.parentGuardian.contacts.length > 0"
              class="mt-1 space-y-1"
            >
              <li
                v-for="contact in sortedContacts(link.parentGuardian.contacts)"
                :key="contact.id ?? contact.key"
                class="flex flex-wrap items-center gap-2 text-sm"
              >
                <UIcon
                  :name="contactTypeIcon(contact.contactTypeId)"
                  class="size-4 shrink-0 text-muted"
                />
                <span class="text-muted">
                  {{ contactTypeName(contact.contactTypeId) }}:
                </span>
                <span class="font-medium break-all text-highlighted">
                  {{ contact.value }}
                </span>
                <UBadge
                  v-if="contact.isPrimary"
                  color="primary"
                  variant="subtle"
                  size="sm"
                >
                  {{ t('dictionary.students.profile.contact.primary') }}
                </UBadge>
                <span
                  v-if="contact.note.trim()"
                  class="break-words text-muted"
                >
                  — {{ contact.note.trim() }}
                </span>
              </li>
            </ul>
            <p
              v-else
              class="mt-1 text-sm text-muted"
            >
              {{ t('dictionary.students.profile.contact.noContacts') }}
            </p>
          </div>
        </article>
      </div>
    </UPageCard>

    <ParentGuardianAddDialog
      v-model:open="addOpen"
      :student-code="studentCode"
      :contact-types="contactTypes"
      :relations="relations"
      :excluded-guardian-ids="excludedGuardianIds"
      @updated="onProfileUpdated"
    />

    <ParentGuardianEditDialog
      v-model:open="editOpen"
      :guardian="editTarget"
      :contact-types="contactTypes"
      @updated="onGuardianUpdated"
    />

    <ParentGuardianChangeRelationDialog
      v-model:open="changeRelationOpen"
      :student-code="studentCode"
      :link="changeRelationTarget"
      :relations="relations"
      @updated="onProfileUpdated"
    />

    <ParentGuardianRemoveDialog
      v-model:open="removeOpen"
      :student-code="studentCode"
      :link="removeTarget"
      @updated="onProfileUpdated"
    />
  </section>
</template>

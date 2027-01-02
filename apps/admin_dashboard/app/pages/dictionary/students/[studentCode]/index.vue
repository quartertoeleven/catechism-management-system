<script setup lang="ts">
import StudentContactInfoSection from '~/components/students/StudentContactInfoSection.vue'
import StudentParishInfoSection from '~/components/students/StudentParishInfoSection.vue'
import StudentPersonalInfoSection from '~/components/students/StudentPersonalInfoSection.vue'
import { useStudentProfileContext } from '~/composables/useStudentProfileContext'
import type {
  StudentContactInfo,
  StudentParishInfo,
  StudentPersonalInfo
} from '~/types/student-profile'

const {
  profile,
  contactTypes,
  saveProfile
} = useStudentProfileContext()

function onPersonalSave(
  value: StudentPersonalInfo,
  done: (success: boolean) => void
): void {
  const current = profile.value
  if (!current) {
    done(false)
    return
  }
  void saveProfile(
    { ...current, personal: { ...value } },
    'dictionary.students.profile.personal.success'
  ).then(done)
}

function onParishSave(
  value: StudentParishInfo,
  done: (success: boolean) => void
): void {
  const current = profile.value
  if (!current) {
    done(false)
    return
  }
  void saveProfile(
    { ...current, parish: { ...value } },
    'dictionary.students.profile.parish.success'
  ).then(done)
}

function onContactSave(
  value: StudentContactInfo,
  done: (success: boolean) => void
): void {
  const current = profile.value
  if (!current) {
    done(false)
    return
  }
  void saveProfile(
    {
      ...current,
      contact: {
        address1: value.address1,
        address2: value.address2,
        contacts: value.contacts.map(contact => ({ ...contact }))
      }
    },
    'dictionary.students.profile.contact.success'
  ).then(done)
}
</script>

<template>
  <div
    v-if="profile"
    class="flex min-w-0 flex-1 flex-col gap-6"
  >
    <StudentPersonalInfoSection
      :code="profile.code"
      :personal="profile.personal"
      @save="onPersonalSave"
    />

    <StudentParishInfoSection
      :parish="profile.parish"
      @save="onParishSave"
    />

    <StudentContactInfoSection
      :contact-info="profile.contact"
      :contact-types="contactTypes"
      :parent-guardians="profile.parentGuardians"
      @save="onContactSave"
    />
  </div>
</template>

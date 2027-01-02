<script setup lang="ts">
import StudentParentGuardianSection from '~/components/students/StudentParentGuardianSection.vue'
import { useStudentProfileContext } from '~/composables/useStudentProfileContext'

const {
  profile,
  contactTypes,
  relations,
  onProfileUpdated,
  onGuardianUpdated
} = useStudentProfileContext()
</script>

<template>
  <div
    v-if="profile"
    class="flex min-w-0 flex-1 flex-col gap-6"
  >
    <StudentParentGuardianSection
      :student-code="profile.code"
      :links="profile.parentGuardians"
      :contact-types="contactTypes"
      :relations="relations"
      @profile-updated="onProfileUpdated"
      @guardian-updated="onGuardianUpdated"
    />
  </div>
</template>

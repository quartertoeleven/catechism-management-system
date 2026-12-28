<script setup lang="ts">
definePageMeta({
  key: 'grade-area'
})

const route = useRoute()
const { t } = useI18n()

const gradeId = computed(() => {
  const value = route.params.gradeId
  return typeof value === 'string' ? value : ''
})

const title = computed(() => {
  const titleKey = route.meta.titleKey
  return titleKey ? t(titleKey) : t('gradeSchedules.title')
})
</script>

<template>
  <GradesGradeAreaPanel :title="title">
    <NuxtPage :key="gradeId" />
  </GradesGradeAreaPanel>
</template>

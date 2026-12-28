<script setup lang="ts">
definePageMeta({
  key: 'grade-area'
})

const route = useRoute()

const gradeId = computed(() => {
  const value = route.params.gradeId
  return typeof value === 'string' ? value : ''
})
</script>

<template>
  <GradesGradeAreaPanel>
    <NuxtPage :key="gradeId" />
  </GradesGradeAreaPanel>
</template>

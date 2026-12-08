<template>
  <div class="center-stage">
    <p class="muted">Redirecting to upload…</p>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useKioskStore } from '../../stores/kiosk'

const router = useRouter()
const kiosk = useKioskStore()

onMounted(() => {
  kiosk.setService('print')
  router.push('/upload')
})
</script>

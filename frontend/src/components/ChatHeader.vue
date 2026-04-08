<script setup lang="ts">
interface Props {
  isLoading?: boolean
}

withDefaults(defineProps<Props>(), {
  isLoading: false,
})

const emit = defineEmits<{
  reset: []
}>()

const handleReset = () => {
  emit('reset');
};
</script>

<template>
  <div class="flex justify-between items-center p-4 bg-[#242223] border-b-2 border-[#5e7e4d]">
    <h1 class="text-2xl text-white m-0">The Superintendent</h1>
    <button
      @click="handleReset"
      :disabled="isLoading"
      class="px-4 py-2 bg-[#5e7e4d] text-white rounded cursor-pointer hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-opacity"
    >
      New chat
    </button>
  </div>
</template>

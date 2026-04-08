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
  <div class="flex justify-between items-center p-4 bg-white border-b border-gray-200">
    <h1 class="text-2xl text-gray-800 m-0">The Superintendent</h1>
    <button
      @click="handleReset"
      :disabled="isLoading"
      class="px-4 py-2 bg-red-500 text-white rounded cursor-pointer hover:bg-red-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
    >
      New chat
    </button>
  </div>
</template>

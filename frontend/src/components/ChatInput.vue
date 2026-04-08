<script setup lang="ts">
import { ref, computed } from 'vue';

interface Props {
  disabled?: boolean;
}

withDefaults(defineProps<Props>(), {
  disabled: false,
});

const emit = defineEmits<{
  send: [message: string];
}>();

const inputValue = ref('');

const handleKeyDown = (event: KeyboardEvent) => {
  if (event.key === 'Enter') {
    if (event.shiftKey) {
      // Allow Shift+Enter to create newline (default behavior)
      return;
    }
    // Enter without Shift: send message
    event.preventDefault();
    handleSend();
  }
};

const handleSend = () => {
  const trimmedMessage = inputValue.value.trim();
  if (trimmedMessage) {
    emit('send', trimmedMessage);
    inputValue.value = '';
  }
};

const isDisabled = computed(() => !inputValue.value.trim());
</script>

<template>
  <div class="flex gap-2 p-4 bg-white border-t border-gray-200">
    <textarea
      v-model="inputValue"
      @keydown="handleKeyDown"
      :disabled="disabled"
      placeholder="Type your message... (Shift+Enter for newline, Enter to send)"
      class="flex-1 p-3 border border-gray-300 rounded font-inherit text-sm resize-vertical max-h-[100px] disabled:opacity-50 disabled:cursor-not-allowed focus:outline-none focus:border-blue-500"
    ></textarea>
    <button
      @click="handleSend"
      :disabled="disabled || isDisabled"
      class="px-6 py-3 bg-green-500 text-white rounded cursor-pointer hover:bg-green-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-sm font-medium"
    >
      Send
    </button>
  </div>
</template>

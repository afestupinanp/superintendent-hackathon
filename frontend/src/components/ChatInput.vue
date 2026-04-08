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
  <div class="flex gap-2 p-4 bg-[#242223] border-t-2 border-[#5e7e4d]">
    <textarea
      v-model="inputValue"
      @keydown="handleKeyDown"
      :disabled="disabled"
      placeholder="Type your message... (Shift+Enter for newline, Enter to send)"
      class="flex-1 p-3 border border-[#5e7e4d] rounded font-inherit text-sm resize-vertical max-h-[100px] bg-gray-900 text-white placeholder-gray-500 disabled:opacity-50 disabled:cursor-not-allowed focus:outline-none focus:border-[#5e7e4d] focus:ring-1 focus:ring-[#5e7e4d]"
    ></textarea>
    <button
      @click="handleSend"
      :disabled="disabled || isDisabled"
      class="px-6 py-3 bg-[#5e7e4d] text-white rounded cursor-pointer hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-opacity text-sm font-medium"
    >
      Send
    </button>
  </div>
</template>

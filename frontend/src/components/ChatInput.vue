<script setup lang="ts">
import { ref, computed } from 'vue';

interface Props {
  disabled?: boolean;
}

withDefaults(defineProps<Props>(), {
  disabled: false,
});

const emit = defineEmits<{
  send: [message: string, generateVoice: boolean];
}>();

const inputValue = ref('');
const shouldGenerateVoice = ref(false);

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
    emit('send', trimmedMessage, shouldGenerateVoice.value);
    inputValue.value = '';
  }
};

const isDisabled = computed(() => !inputValue.value.trim());
</script>

<template>
  <div class="p-4 bg-[#242223] border-t-2 border-[#5e7e4d]">
    <div class="space-y-5 align-middle">
      <!-- A simple blue checkbox -->
      <input v-model="shouldGenerateVoice" type="checkbox" class="accent-[#5e7e4d] h-5 w-5">
      <label for="generateVoice" class="ml-2 text-sm text-white">Generate Voice (will take longer to respond)</label>
    </div>
    <div class="flex gap-2">
      <textarea
        v-model="inputValue"
        @keydown="handleKeyDown"
        :readonly="disabled"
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
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import axios from 'axios';
import ChatHeader from '../components/ChatHeader.vue';
import ChatMessages from '../components/ChatMessages.vue';
import ChatInput from '../components/ChatInput.vue';

interface Message {
  id: string;
  sender: 'user' | 'superintendent';
  text: string;
  emotion?: 'happy' | 'normal' | 'angry' | 'sad';
}

// Create axios instance
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
});

// State
const messages = ref<Message[]>([]);
const isLoading = ref(false);
let messageIdCounter = 0;

// Helper to get next message ID
const getNextMessageId = () => {
  return `msg_${++messageIdCounter}`;
};

// Play sound helper
const playSound = (filename: string) => {
  try {
    const audio = new Audio(new URL(`../assets/sounds/${filename}`, import.meta.url).href);
    audio.play().catch(() => {
      // Silently handle play errors (user gesture restrictions, etc.)
    });
  } catch (error) {
    console.error('Error playing sound:', error);
  }
};

// Send message function
const handleSendMessage = async (message: string) => {
  // Play send sound immediately
  playSound('message_sent.ogg');

  // Add user message to chat
  const userMessageId = getNextMessageId();
  messages.value.push({
    id: userMessageId,
    sender: 'user',
    text: message,
  });

  // Set loading state
  isLoading.value = true;

  try {
    // Send to backend
    const response = await api.post('/chat', {
      message: message,
    });

    // Play incoming message sound
    playSound('new_message.ogg');

    // Add superintendent message to chat
    const superintendentMessageId = getNextMessageId();
    messages.value.push({
      id: superintendentMessageId,
      sender: 'superintendent',
      text: response.data.message,
      emotion: response.data.icon_type,
    });
  } catch (error) {
    console.error('Error sending message:', error);
    // Add error message to chat
    const errorMessageId = getNextMessageId();
    messages.value.push({
      id: errorMessageId,
      sender: 'superintendent',
      text: 'Sorry, something went wrong. Please try again.',
      emotion: 'angry',
    });
  } finally {
    isLoading.value = false;
  }
};

// Reset chat function
const handleResetChat = () => {
  messages.value = [];
  messageIdCounter = 0;
  playSound('bye_bye.ogg');
};
</script>

<template>
  <div class="flex flex-col h-screen bg-gray-100">
    <ChatHeader :is-loading="isLoading" @reset="handleResetChat" />
    <ChatMessages :messages="messages" :is-loading="isLoading" />
    <ChatInput :disabled="isLoading" @send="handleSendMessage" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import axios from 'axios';
import ChatHeader from '../components/ChatHeader.vue';
import ChatMessages from '../components/ChatMessages.vue';
import ChatInput from '../components/ChatInput.vue';

interface Message {
  id: string;
  sender: 'user' | 'superintendent';
  text: string;
  emotion?: 'happy' | 'normal' | 'angry' | 'sad';
  audio_url?: string;
}

// Create axios instance
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
});

// State
const messages = ref<Message[]>([]);
const isLoading = ref(false);
const currentAnimationFrame = ref(0);
let messageIdCounter = 0;
let lastAnimationTime = 0;
const ANIMATION_DELAY = 500; // milliseconds between image cycles

// Preload images
const reactionImages = ref<Record<string, string>>({});

const preloadImages = async () => {
  const imageNames = ['angry', 'happy', 'normal', 'processing_1', 'processing_2', 'sad'];
  const loadPromises = imageNames.map(async (name) => {
    try {
      const imageModule = await import(`../assets/images/${name}.png`);
      reactionImages.value[name] = imageModule.default;
    } catch (error) {
      console.error(`Failed to load image: ${name}`, error);
    }
  });
  await Promise.all(loadPromises);
};

// Determine which reaction image to show
const currentReactionImage = computed(() => {
  if (isLoading.value) {
    const processingCycle = currentAnimationFrame.value % 3;
    if (processingCycle === 0) return reactionImages.value['processing_1'];
    if (processingCycle === 1) return reactionImages.value['normal'];
    if (processingCycle === 2) return reactionImages.value['processing_2'];
  }

  // Show emotion-based image from the last superintendent message
  const lastSupMessage = [...messages.value].reverse().find(m => m.sender === 'superintendent');
  const emotion = lastSupMessage?.emotion || 'normal';
  return reactionImages.value[emotion];
});

// Animation loop for loading state with delay
onMounted(async () => {
  await preloadImages();

  let animationId: number;
  const animate = (timestamp: number) => {
    if (isLoading.value) {
      if (timestamp - lastAnimationTime >= ANIMATION_DELAY) {
        currentAnimationFrame.value++;
        lastAnimationTime = timestamp;
      }
    }
    animationId = requestAnimationFrame(animate);
  };
  lastAnimationTime = performance.now();
  animate(performance.now());
});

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
const handleSendMessage = async (message: string, generateVoice: boolean) => {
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
      generate_voice: generateVoice,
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
      audio_url: response.data.audio_url,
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
  currentAnimationFrame.value = 0;
  playSound('bye_bye.ogg');
};
</script>

<template>
  <div class="flex flex-col h-screen bg-[#242223]">
    <ChatHeader :is-loading="isLoading" @reset="handleResetChat" />
    
    <!-- Reaction Image - Horizontally centered before chat, 1/3 of height -->
    <div class="flex-shrink-0 flex items-center justify-center px-4 py-4">
      <img 
        v-if="currentReactionImage" 
        :src="currentReactionImage" 
        alt="reaction"
        class="h-24 object-contain"
      />
    </div>
    
    <!-- Chat Messages - Reduced height to make room for reaction image -->
    <div class="flex-1 overflow-y-auto">
      <ChatMessages :messages="messages" :is-loading="isLoading" />
    </div>
    
    <ChatInput :disabled="isLoading" @send="handleSendMessage" />
  </div>
</template>

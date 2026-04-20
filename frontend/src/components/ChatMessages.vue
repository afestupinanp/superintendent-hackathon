<script setup lang="ts">
import { ref } from 'vue';
import PlayIcon from './icons/PlayIcon.vue';
import PauseIcon from './icons/PauseIcon.vue';

interface Message {
    id: string
    sender: 'user' | 'superintendent'
    text: string
    emotion?: 'happy' | 'normal' | 'angry' | 'sad'
    audio_url?: string
}

interface Props {
    messages: Message[]
    isLoading?: boolean
}


withDefaults(defineProps<Props>(), {
    isLoading: false,
});

const playingAudioId = ref<string | null>(null);
const pausedAudioId = ref<string | null>(null);

const playAudio = (messageId: string, audioUrl: string) => {
    const audio = document.querySelector(`audio[data-message-id="${messageId}"]`) as HTMLAudioElement;
    
    if (!audio) return;

    // If clicking the same audio that's currently playing, toggle pause
    if (playingAudioId.value === messageId) {
        if (audio.paused) {
            // Resume playing
            audio.play().catch(error => {
                console.error('Error playing audio:', error)
            })
            pausedAudioId.value = null
        } else {
            // Pause
            audio.pause()
            pausedAudioId.value = messageId
        }
        return
    }

    // Stop any currently playing audio
    if (playingAudioId.value) {
        const currentAudio = document.querySelector(`audio[data-message-id="${playingAudioId.value}"]`) as HTMLAudioElement
        if (currentAudio) {
            currentAudio.pause()
            currentAudio.currentTime = 0
        }
    }

    // Play the new audio
    playingAudioId.value = messageId
    pausedAudioId.value = null
    audio.currentTime = 0
    audio.play().catch(error => {
        console.error('Error playing audio:', error)
    })

    // Reset when audio ends
    audio.onended = () => {
        playingAudioId.value = null
        pausedAudioId.value = null
    }
};

const autoPlayAudio = (messageId: string, audioUrl: string) => {
    // Auto-play after a short delay to ensure DOM is ready
    setTimeout(() => {
        playAudio(messageId, audioUrl);
    }, 100);
};
</script>

<template>
    <div class="flex-1 overflow-y-auto p-4 flex flex-col gap-3 bg-[#242223]">
        <div
            v-for="message in messages"
            :key="message.id"
            :class="['flex', message.sender === 'user' ? 'justify-end' : 'justify-start']"
        >
            <div class="flex gap-2 items-center max-w-full">
                <div
                    :class="[
                        'p-3 rounded break-words whitespace-pre-wrap text-white',
                        message.sender === 'user'
                            ? 'bg-[#5e7e4d]'
                            : 'bg-gray-800'
                    ]"
                >
                    {{ message.text }}
                    
                    <!-- Audio element -->
                    <audio 
                        v-if="message.audio_url"
                        :data-message-id="message.id"
                        :src="`http://localhost:8000${message.audio_url}`"
                        @loadedmetadata="message.audio_url && message.sender === 'superintendent' ? autoPlayAudio(message.id, message.audio_url) : null"
                    />
                </div>
                
                <!-- Play icon button for messages with audio (outside message) -->
                <button
                    v-if="message.audio_url"
                    @click="playAudio(message.id, message.audio_url)"
                    :class="[
                        'flex-shrink-0 p-2 rounded-full transition-all',
                        'hover:bg-opacity-70 focus:outline-none focus:ring-2',
                        message.sender === 'user'
                            ? 'bg-[#4a6b3d] hover:bg-[#3d5a31] text-white'
                            : 'bg-gray-700 hover:bg-gray-600 text-white',
                        playingAudioId === message.id ? 'ring-2' : ''
                    ]"
                    :title="`${playingAudioId === message.id ? 'Playing' : 'Play'} audio`"
                >
                    <PauseIcon v-if="playingAudioId === message.id" />
                    <PlayIcon v-else />
                </button>
            </div>
        </div>

        <div v-if="isLoading" class="p-4 text-center text-gray-400 italic">Loading...</div>
    </div>
</template>

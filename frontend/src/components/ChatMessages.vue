<script setup lang="ts">
interface Message {
    id: string
    sender: 'user' | 'superintendent'
    text: string
    emotion?: 'happy' | 'normal' | 'angry' | 'sad'
}

interface Props {
    messages: Message[]
    isLoading?: boolean
}

withDefaults(defineProps<Props>(), {
    isLoading: false,
})

const getEmotionEmoji = (emotion?: string): string => {
    switch (emotion) {
        case 'happy':
            return '😊';
        case 'angry':
            return '😠';
        case 'sad':
            return '😢';
        case 'normal':
        default:
            return '😐';
    }
};
</script>

<template>
    <div class="flex-1 overflow-y-auto p-4 flex flex-col gap-3">
        <div
            v-for="message in messages"
            :key="message.id"
            :class="['flex', message.sender === 'user' ? 'justify-end' : 'justify-start']"
        >
            <div class="flex gap-2 items-start max-w-[70%]">
                <span v-if="message.sender === 'superintendent'" class="text-2xl">
                    {{ getEmotionEmoji(message.emotion) }}
                </span>
                <div
                    :class="[
                        'p-3 rounded break-words whitespace-pre-wrap',
                        message.sender === 'user'
                            ? 'bg-blue-500 text-white'
                            : 'bg-white text-gray-800'
                    ]"
                >
                    {{ message.text }}
                </div>
            </div>
        </div>

        <div v-if="isLoading" class="p-4 text-center text-gray-600 italic">Loading...</div>
    </div>
</template>

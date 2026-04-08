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
});
</script>

<template>
    <div class="flex-1 overflow-y-auto p-4 flex flex-col gap-3 bg-[#242223]">
        <div
            v-for="message in messages"
            :key="message.id"
            :class="['flex', message.sender === 'user' ? 'justify-end' : 'justify-start']"
        >
            <div class="flex gap-2 items-start max-w-[70%]">
                <div
                    :class="[
                        'p-3 rounded break-words whitespace-pre-wrap text-white',
                        message.sender === 'user'
                            ? 'bg-[#5e7e4d]'
                            : 'bg-gray-800'
                    ]"
                >
                    {{ message.text }}
                </div>
            </div>
        </div>

        <div v-if="isLoading" class="p-4 text-center text-gray-400 italic">Loading...</div>
    </div>
</template>

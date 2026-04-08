<script setup lang="ts">
import { useRouter } from 'vue-router';

const router = useRouter();

const goToChat = () => {
  router.push({ name: 'chat' });
};
</script>

<template>
  <div class="min-h-screen flex flex-col bg-[#242223]">
    <!-- Header -->
    <div class="flex justify-between items-center p-4 bg-[#242223] border-b-2 border-[#5e7e4d]">
      <h1 class="text-2xl text-white m-0">The Superintendent</h1>
      <button
        @click="goToChat"
        class="px-4 py-2 bg-[#5e7e4d] text-white rounded cursor-pointer hover:opacity-90 transition-opacity"
      >
        Back to Chat
      </button>
    </div>

    <!-- About Content -->
    <div class="flex-1 flex items-center justify-center p-8">
      <div class="max-w-2xl w-full">
        <div class="bg-[#35302e] border-2 border-[#5e7e4d] rounded-lg p-8 text-white">
          <h2 class="text-3xl font-bold text-[#5e7e4d] mb-6">About This Project</h2>
          
          <div class="space-y-4 text-lg leading-relaxed">
            <div>
              <h3 class="text-xl font-semibold text-[#5e7e4d] mb-2">What is The Superintendent?</h3>
              <p>
                <span class="font-semibold text-[#5e7e4d]">The Superintendent</span> is an Urban Infrastructure AI inspired by the legendary AI character from Halo 3: ODST. 
                With a distinctive personality and bureaucratic demeanor, it processes requests through city management subroutines. 
                It communicates using civic warnings, municipal directives, and automated public service announcements—always concise, 
                fragmented, and sometimes appearing frustrated when facing obstacles or unauthorized access.
              </p>
            </div>

            <div>
              <h3 class="text-xl font-semibold text-[#5e7e4d] mb-2">The Project</h3>
              <p>
                This is a small project created for the 
                <span class="font-semibold">Leanware Hackathon</span> by 
                <span class="font-semibold">Andrés Felipe Estupiñan Peláez</span> to demonstrate the powerful capabilities of 
                <span class="font-semibold">LangChain</span> and its tool integration features.
              </p>
            </div>

            <p>
              This application showcases how LangChain can be used to build intelligent agents that can interact with 
              various tools and capabilities, providing a seamless user experience through natural language interaction.
            </p>

            <div class="pt-4 mt-6 border-t border-[#5e7e4d]">
              <p class="text-sm text-gray-300">
                Built with Vue 3, TypeScript, Tailwind CSS, and Python with LangChain
              </p>
              <p class="text-sm text-gray-300 mt-2">
                This entire project was created with Claude Haiku 4.5
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

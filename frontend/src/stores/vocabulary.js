import { defineStore } from 'pinia'
import { vocabularyApi } from '../api/services'

export const useVocabularyStore = defineStore('vocabulary', {
  state: () => ({
    vocabulary: [],
    loading: false
  }),

  actions: {
    async fetchVocabulary(status = null) {
      this.loading = true
      try {
        const userId = localStorage.getItem('user_id')
        const params = status ? { status } : {}
        const response = await vocabularyApi.getVocabulary(userId, params)
        this.vocabulary = response.data
      } finally {
        this.loading = false
      }
    },

    async addWord(wordId, status = 'learning') {
      const userId = localStorage.getItem('user_id')
      await vocabularyApi.addWord(userId, { word_id: wordId, status })
      await this.fetchVocabulary()
    },

    async updateWord(vocabId, data) {
      const userId = localStorage.getItem('user_id')
      await vocabularyApi.updateWord(userId, vocabId, data)
      await this.fetchVocabulary()
    },

    async deleteWord(vocabId) {
      const userId = localStorage.getItem('user_id')
      await vocabularyApi.deleteWord(userId, vocabId)
      await this.fetchVocabulary()
    }
  }
})

import api from './index'

export const authApi = {
  register(data) {
    return api.post('/auth/register', data)
  },
  login(data) {
    return api.post('/auth/login', data)
  },
  refresh(data) {
    return api.post('/auth/refresh', data)
  }
}

export const novelApi = {
  getNovels(params) {
    return api.get('/novels', { params })
  },
  getNovel(id) {
    return api.get(`/novels/${id}`)
  },
  createNovel(data) {
    return api.post('/novels', data)
  },
  getChapters(novelId) {
    return api.get(`/novels/${novelId}/chapters`)
  },
  getChapter(novelId, chapterId) {
    return api.get(`/novels/${novelId}/chapters/${chapterId}`)
  }
}

export const wordApi = {
  search(q, language = 'en', limit = 10) {
    return api.get('/words/search', { params: { q, language, limit } })
  },
  getWord(id) {
    return api.get(`/words/${id}`)
  }
}

export const vocabularyApi = {
  getVocabulary(userId, params) {
    return api.get(`/users/${userId}/vocabulary`, { params })
  },
  addWord(userId, data) {
    return api.post(`/users/${userId}/vocabulary`, data)
  },
  updateWord(userId, vocabId, data) {
    return api.patch(`/users/${userId}/vocabulary/${vocabId}`, data)
  },
  deleteWord(userId, vocabId) {
    return api.delete(`/users/${userId}/vocabulary/${vocabId}`)
  }
}

export const progressApi = {
  get(novelId) {
    const userId = localStorage.getItem('user_id')
    return api.get(`/users/${userId}/reading-progress/${novelId}`)
  },
  update(novelId, data) {
    const userId = localStorage.getItem('user_id')
    return api.patch(`/users/${userId}/reading-progress/${novelId}`, data)
  }
}

export const chapterStatsApi = {
  get(novelId, chapterId) {
    const userId = localStorage.getItem('user_id')
    return api.get(`/users/${userId}/chapter-stats/${novelId}/${chapterId}`)
  },
  update(novelId, chapterId, data) {
    const userId = localStorage.getItem('user_id')
    return api.put(`/users/${userId}/chapter-stats/${novelId}/${chapterId}`, data)
  }
}

export const reviewApi = {
  getDueReviews() {
    const userId = localStorage.getItem('user_id')
    return api.get(`/users/${userId}/reviews/due`)
  },
  submitReview(vocabId, data) {
    const userId = localStorage.getItem('user_id')
    return api.post(`/users/${userId}/reviews/${vocabId}`, data)
  },
  getReviewStats() {
    const userId = localStorage.getItem('user_id')
    return api.get(`/users/${userId}/reviews/stats`)
  }
}

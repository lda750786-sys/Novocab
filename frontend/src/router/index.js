import { createRouter, createWebHistory } from 'vue-router'
import Novels from '../views/Novels.vue'
import NovelDetail from '../views/NovelDetail.vue'
import Reading from '../views/Reading.vue'
import Vocabulary from '../views/Vocabulary.vue'
import Profile from '../views/Profile.vue'
import Review from '../views/Review.vue'
import ReviewHistory from '../views/ReviewHistory.vue'
import Practice from '../views/Practice.vue'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'

const routes = [
  { path: '/', name: 'Novels', component: Novels },
  { path: '/login', name: 'Login', component: Login },
  { path: '/register', name: 'Register', component: Register },
  { path: '/novels', name: 'Novels', component: Novels },
  { path: '/novels/:id', name: 'NovelDetail', component: NovelDetail },
  { path: '/read/:novelId/:chapterId', name: 'Reading', component: Reading },
  { path: '/practice/:novelId/:chapterId', name: 'Practice', component: Practice },
  { path: '/vocabulary', name: 'Vocabulary', component: Vocabulary },
  { path: '/profile', name: 'Profile', component: Profile },
  { path: '/review', name: 'Review', component: Review },
  { path: '/review-history', name: 'ReviewHistory', component: ReviewHistory },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  const publicPages = ['/login', '/register', '/', '/novels']

  if (!publicPages.includes(to.path) && !token) {
    next('/login')
  } else {
    next()
  }
})

// 底部导航的页面可以在未登录时访问
const bottomNavPages = ['/novels', '/vocabulary', '/profile']

export default router

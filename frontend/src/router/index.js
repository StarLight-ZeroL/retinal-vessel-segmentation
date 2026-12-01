import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Layout from '../views/Layout.vue'
import Predict from '../views/Predict.vue'
import History from '../views/History.vue'
import Profile from '../views/Profile.vue'

import Admin from '../views/Admin.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { public: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { public: true }
  },
  {
    path: '/',
    name: 'Layout',
    component: Layout,
    redirect: '/predict',
    children: [
      {
        path: '/predict',
        name: 'Predict',
        component: Predict,
        meta: { title: '血管分割' }
      },
      {
        path: '/history',
        name: 'History',
        component: History,
        meta: { title: '历史记录' }
      },
      {
        path: '/profile',
        name: 'Profile',
        component: Profile,
        meta: { title: '个人中心' }
      },
      {
        path: '/admin',
        name: 'Admin',
        component: Admin,
        meta: { title: '用户管理' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  if (!to.meta.public && !userStore.token) {
    next('/login')
  } else if ((to.path === '/login' || to.path === '/register') && userStore.token) {
    next('/')
  } else {
    next()
  }
})

export default router
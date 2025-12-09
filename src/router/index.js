import { createRouter, createWebHistory } from 'vue-router'

// 懒加载导入基本页面组件
const Page1 = () => import('../components/pages/Page1.vue')
const Page2 = () => import('../components/pages/Page2.vue')
const Page3 = () => import('../components/pages/Page3.vue')
const Page4 = () => import('../components/pages/Page4.vue')
const Page5 = () => import('../components/pages/Page5.vue')
const Page6 = () => import('../components/pages/Page6.vue')





// 路由配置
const routes = [
  // 基本页面路由
  { path: '/', redirect: '/page1' },
  { path: '/page1', name: 'Page1', component: Page1 },
  { path: '/page2', name: 'Page2', component: Page2 },
  { path: '/page3', name: 'Page3', component: Page3 },
  { path: '/page4', name: 'Page4', component: Page4 },
  { path: '/page5', name: 'Page5', component: Page5 },
  { path: '/page6', name: 'Page6', component: Page6 }
]

// 创建路由实例
const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
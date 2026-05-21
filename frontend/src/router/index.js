import { createRouter, createWebHistory } from "vue-router";

import { isAuthenticated } from "../services/auth";
import CabinetPage from "../pages/CabinetPage.vue";
import LoginPage from "../pages/LoginPage.vue";
import RegisterPage from "../pages/RegisterPage.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      redirect: "/profile",
    },
    {
      path: "/register",
      name: "register",
      component: RegisterPage,
      meta: { guestOnly: true },
    },
    {
      path: "/login",
      name: "login",
      component: LoginPage,
      meta: { guestOnly: true },
    },
    {
      path: "/profile",
      name: "profile",
      component: CabinetPage,
      meta: { requiresAuth: true },
    },
  ],
});

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !isAuthenticated()) {
    return { name: "login" };
  }

  if (to.meta.guestOnly && isAuthenticated()) {
    return { name: "profile" };
  }

  return true;
});

export default router;

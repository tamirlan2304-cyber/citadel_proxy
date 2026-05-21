<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRouter } from "vue-router";

import { clearToken, isAuthenticated } from "./services/auth";

const router = useRouter();
const authenticated = ref(isAuthenticated());

const navItems = computed(() => {
  if (authenticated.value) {
    return [{ title: "Cabinet", to: "/profile", icon: "mdi-view-dashboard-outline" }];
  }

  return [
    { title: "Register", to: "/register", icon: "mdi-account-plus-outline" },
    { title: "Login", to: "/login", icon: "mdi-login" },
  ];
});

function syncAuth() {
  authenticated.value = isAuthenticated();
}

function logout() {
  clearToken();
  router.push("/login");
}

onMounted(() => {
  window.addEventListener("auth-changed", syncAuth);
});

onUnmounted(() => {
  window.removeEventListener("auth-changed", syncAuth);
});
</script>

<template>
  <v-app>
    <v-app-bar color="surface" elevation="1" height="64">
      <v-container class="app-bar-content">
        <router-link class="brand-link" to="/profile">
          <v-icon color="primary" icon="mdi-shield-key-outline" size="28" />
          <span>Proxy Server</span>
        </router-link>

        <v-spacer />

        <v-btn
          v-for="item in navItems"
          :key="item.to"
          :prepend-icon="item.icon"
          :to="item.to"
          variant="text"
        >
          {{ item.title }}
        </v-btn>

        <v-btn
          v-if="authenticated"
          prepend-icon="mdi-logout"
          variant="text"
          @click="logout"
        >
          Logout
        </v-btn>
      </v-container>
    </v-app-bar>

    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>

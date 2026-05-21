<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";

import { apiRequest } from "../services/api";
import { setToken } from "../services/auth";

const router = useRouter();
const loading = ref(false);
const error = ref("");

const form = reactive({
  email: "",
  password: "",
});

async function login() {
  error.value = "";
  loading.value = true;

  try {
    const response = await apiRequest("/auth/login", {
      method: "POST",
      body: JSON.stringify(form),
    });

    setToken(response.access_token);
    router.push("/profile");
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <section class="auth-page">
    <v-card class="auth-card" elevation="2">
      <v-card-title class="auth-title">
        Login
      </v-card-title>

      <v-card-text>
        <v-alert v-if="error" class="mb-4" type="error" variant="tonal">
          {{ error }}
        </v-alert>

        <v-form @submit.prevent="login">
          <v-text-field
            v-model="form.email"
            autocomplete="email"
            label="Email"
            prepend-inner-icon="mdi-email-outline"
            type="email"
            variant="outlined"
          />

          <v-text-field
            v-model="form.password"
            autocomplete="current-password"
            label="Password"
            prepend-inner-icon="mdi-lock-outline"
            type="password"
            variant="outlined"
          />

          <v-btn
            block
            color="primary"
            :loading="loading"
            prepend-icon="mdi-login"
            size="large"
            type="submit"
          >
            Login
          </v-btn>
        </v-form>
      </v-card-text>

      <v-card-actions class="auth-actions">
        <v-btn variant="text" @click="router.push('/register')">
          Create an account
        </v-btn>
      </v-card-actions>
    </v-card>
  </section>
</template>

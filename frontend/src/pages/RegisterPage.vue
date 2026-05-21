<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";

import { apiRequest } from "../services/api";

const router = useRouter();
const loading = ref(false);
const error = ref("");
const success = ref("");

const form = reactive({
  email: "",
  password: "",
  password_confirm: "",
});

async function register() {
  error.value = "";
  success.value = "";
  loading.value = true;

  try {
    await apiRequest("/auth/register", {
      method: "POST",
      body: JSON.stringify(form),
    });

    success.value = "Registration complete. The activation key has been sent to your email.";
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
        Create Account
      </v-card-title>

      <v-card-text>
        <v-alert v-if="error" class="mb-4" type="error" variant="tonal">
          {{ error }}
        </v-alert>

        <v-alert v-if="success" class="mb-4" type="success" variant="tonal">
          {{ success }}
        </v-alert>

        <v-form @submit.prevent="register">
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
            autocomplete="new-password"
            label="Password"
            prepend-inner-icon="mdi-lock-outline"
            type="password"
            variant="outlined"
          />

          <v-text-field
            v-model="form.password_confirm"
            autocomplete="new-password"
            label="Confirm password"
            prepend-inner-icon="mdi-lock-check-outline"
            type="password"
            variant="outlined"
          />

          <v-btn
            block
            color="primary"
            :loading="loading"
            prepend-icon="mdi-account-plus-outline"
            size="large"
            type="submit"
          >
            Register
          </v-btn>
        </v-form>
      </v-card-text>

      <v-card-actions class="auth-actions">
        <v-btn variant="text" @click="router.push('/login')">
          I already have an account
        </v-btn>
      </v-card-actions>
    </v-card>
  </section>
</template>

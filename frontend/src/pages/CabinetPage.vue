<script setup>
import { computed, onMounted, reactive, ref } from "vue";

import { apiRequest } from "../services/api";

const loading = ref(true);
const keyLoading = ref(false);
const passwordLoading = ref(false);
const error = ref("");
const success = ref("");
const user = ref(null);

const passwordForm = reactive({
  old_password: "",
  new_password: "",
});

const activationKeyStatus = computed(() => {
  return user.value?.has_activation_key ? "Issued and sent by email" : "No active key";
});

const activationKeyExpires = computed(() => {
  if (!user.value?.activation_key_expires) {
    return "";
  }

  return new Date(user.value.activation_key_expires).toLocaleString();
});

async function loadProfile() {
  error.value = "";
  loading.value = true;

  try {
    user.value = await apiRequest("/users/me");
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
}

async function refreshKey() {
  error.value = "";
  success.value = "";
  keyLoading.value = true;

  try {
    const response = await apiRequest("/users/me/activation-key", {
      method: "POST",
    });

    user.value = {
      ...user.value,
      has_activation_key: true,
    };
    success.value = response.message;
    await loadProfile();
  } catch (err) {
    error.value = err.message;
  } finally {
    keyLoading.value = false;
  }
}

async function changePassword() {
  error.value = "";
  success.value = "";
  passwordLoading.value = true;

  try {
    await apiRequest("/users/me/change-password", {
      method: "POST",
      body: JSON.stringify(passwordForm),
    });

    passwordForm.old_password = "";
    passwordForm.new_password = "";
    success.value = "Password changed.";
  } catch (err) {
    error.value = err.message;
  } finally {
    passwordLoading.value = false;
  }
}

onMounted(loadProfile);
</script>

<template>
  <section class="cabinet-page">
    <v-container class="cabinet-container">
      <div class="page-heading">
        <div>
          <p class="eyebrow">Personal cabinet</p>
          <h1>Account and activation key</h1>
        </div>
        <v-btn
          prepend-icon="mdi-refresh"
          variant="tonal"
          @click="loadProfile"
        >
          Refresh
        </v-btn>
      </div>

      <v-alert v-if="error" class="mb-4" type="error" variant="tonal">
        {{ error }}
      </v-alert>

      <v-alert v-if="success" class="mb-4" type="success" variant="tonal">
        {{ success }}
      </v-alert>

      <v-skeleton-loader v-if="loading" type="article, actions" />

      <v-row v-else-if="user" align="stretch">
        <v-col cols="12" md="7">
          <v-card class="panel-card" elevation="1">
            <v-card-title class="panel-title">
              <v-icon color="primary" icon="mdi-key-variant" />
              Activation key
            </v-card-title>

            <v-card-text>
              <v-list density="comfortable">
                <v-list-item
                  prepend-icon="mdi-email-fast-outline"
                  title="Delivery"
                  subtitle="The activation key is sent to your email and is not shown in the web cabinet."
                />
                <v-list-item
                  prepend-icon="mdi-key-outline"
                  title="Key status"
                  :subtitle="activationKeyStatus"
                />
                <v-list-item
                  v-if="activationKeyExpires"
                  prepend-icon="mdi-clock-outline"
                  title="Expires"
                  :subtitle="activationKeyExpires"
                />
              </v-list>

              <v-btn
                class="mt-3"
                color="primary"
                :loading="keyLoading"
                prepend-icon="mdi-key-refresh"
                @click="refreshKey"
              >
                Refresh key
              </v-btn>
            </v-card-text>
          </v-card>

          <v-card class="panel-card mt-4" elevation="1">
            <v-card-title class="panel-title">
              <v-icon color="primary" icon="mdi-account-outline" />
              Profile
            </v-card-title>

            <v-card-text>
              <v-list density="comfortable">
                <v-list-item prepend-icon="mdi-email-outline" title="Email" :subtitle="user.email" />
                <v-list-item prepend-icon="mdi-account-check-outline" title="Status" :subtitle="user.is_active ? 'Active' : 'Inactive'" />
                <v-list-item prepend-icon="mdi-calendar-outline" title="Created" :subtitle="new Date(user.created_at).toLocaleString()" />
              </v-list>
            </v-card-text>
          </v-card>
        </v-col>

        <v-col cols="12" md="5">
          <v-card class="panel-card" elevation="1">
            <v-card-title class="panel-title">
              <v-icon color="primary" icon="mdi-lock-reset" />
              Change password
            </v-card-title>

            <v-card-text>
              <v-form @submit.prevent="changePassword">
                <v-text-field
                  v-model="passwordForm.old_password"
                  autocomplete="current-password"
                  label="Current password"
                  prepend-inner-icon="mdi-lock-outline"
                  type="password"
                  variant="outlined"
                />

                <v-text-field
                  v-model="passwordForm.new_password"
                  autocomplete="new-password"
                  label="New password"
                  prepend-inner-icon="mdi-lock-plus-outline"
                  type="password"
                  variant="outlined"
                />

                <v-btn
                  block
                  color="primary"
                  :loading="passwordLoading"
                  prepend-icon="mdi-content-save-outline"
                  type="submit"
                >
                  Save password
                </v-btn>
              </v-form>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </v-container>
  </section>
</template>

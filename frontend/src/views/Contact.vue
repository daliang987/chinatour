<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(false)
const submitted = ref(false)
const errorMsg = ref('')
const settings = ref({})

const destinations = ['Beijing', 'Shanghai', 'Hong Kong']

const form = ref({
  name: '',
  email: '',
  phone: '',
  destination: 'Beijing',
  travel_date: '',
  group_size: '',
  message: '',
})

onMounted(async () => {
  try {
    const res = await fetch('/api/content/site-settings')
    if (res.ok) settings.value = await res.json()
  } catch {}
})

async function submitForm() {
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await fetch('/api/contact', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form.value),
    })
    const data = await res.json()
    if (data.ok) {
      submitted.value = true
    } else {
      errorMsg.value = data.message || 'Something went wrong.'
    }
  } catch (e) {
    errorMsg.value = 'Network error. Please try again or contact me via WhatsApp.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="contact-page">
    <section class="page-hero">
        <h1>Get in Touch</h1>
        <p>{{ settings.response_time || 'I typically respond within a few hours.' }}</p>
      </section>

    <!-- Submitted state -->
    <section v-if="submitted" style="padding-top: 40px;">
      <div class="container" style="max-width: 560px; text-align: center;">
        <div style="font-size: 3rem; margin-bottom: 16px;">&#x2705;</div>
        <h2 style="margin-bottom: 12px;">Message Sent!</h2>
        <p style="color: var(--color-text-light); margin-bottom: 24px;">
          Thank you for your inquiry. I'll get back to you shortly with a personalized itinerary and quote.
        </p>
        <router-link to="/" class="btn btn-outline">Back to Home</router-link>
      </div>
    </section>

    <!-- Main contact layout -->
    <section v-else>
      <div class="container contact-grid">
        <!-- Left: contact info -->
        <div class="contact-info">
          <h2 style="font-size: 1.4rem; margin-bottom: 20px;">Contact Info</h2>

          <div class="info-item">
            <span class="info-icon">&#x1F4F1;</span>
            <div>
              <strong>WeChat</strong>
              <p>{{ settings.contact_wechat || 'WeChatID_here' }}</p>
            </div>
          </div>

          <div class="info-item">
            <span class="info-icon">&#x1F4DE;</span>
            <div>
              <strong>WhatsApp</strong>
              <p>{{ settings.contact_whatsapp || '+86 000 0000 0000' }}</p>
            </div>
          </div>

          <div class="info-item">
            <span class="info-icon">&#x2709;&#xFE0F;</span>
            <div>
              <strong>Email</strong>
              <p>{{ settings.contact_email || 'wendy@example.com' }}</p>
            </div>
          </div>

          <div class="info-item">
            <span class="info-icon">&#x1F4CB;</span>
            <div>
              <strong>Response Time</strong>
              <p>{{ settings.response_time || 'Usually within 2-4 hours' }}</p>
            </div>
          </div>

          <div style="margin-top: 32px; padding: 20px; background: var(--color-bg-alt); border-radius: 12px;">
            <p style="font-size: 0.9rem; color: var(--color-text-light);">
              Prefer instant messaging? Just reach out on WeChat or WhatsApp — I'm usually online during 9am–9pm Beijing time.
            </p>
          </div>
        </div>

        <!-- Right: form -->
        <div class="contact-form-wrapper">
          <form @submit.prevent="submitForm">
            <div class="form-row">
              <div class="form-group">
                <label for="name">Name *</label>
                <input id="name" v-model="form.name" type="text" required placeholder="Your full name" />
              </div>
              <div class="form-group">
                <label for="email">Email *</label>
                <input id="email" v-model="form.email" type="email" required placeholder="you@example.com" />
              </div>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label for="phone">Phone / WhatsApp</label>
                <input id="phone" v-model="form.phone" type="text" placeholder="+1 234 567 8900" />
              </div>
              <div class="form-group">
                <label for="destination">Destination *</label>
                <select id="destination" v-model="form.destination">
                  <option v-for="d in destinations" :key="d">{{ d }}</option>
                </select>
              </div>
            </div>

            <div class="form-row">
              <div class="form-group">
                <label for="travel_date">Preferred Travel Date</label>
                <input id="travel_date" v-model="form.travel_date" type="date" />
              </div>
              <div class="form-group">
                <label for="group_size">Group Size</label>
                <input id="group_size" v-model.number="form.group_size" type="number" min="1" max="50" placeholder="Number of people" />
              </div>
            </div>

            <div class="form-group full-width">
              <label for="message">Your Message *</label>
              <textarea id="message" v-model="form.message" rows="5" required placeholder="Tell me about your ideal trip — interests, pace, special requests..."></textarea>
            </div>

            <div v-if="errorMsg" class="form-error">{{ errorMsg }}</div>

            <button type="submit" class="btn btn-primary full-width" :disabled="loading">
              {{ loading ? 'Sending...' : 'Send Inquiry' }}
            </button>
          </form>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.contact-grid {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 48px;
  margin-top: 40px;
}

.info-item {
  display: flex;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 20px;
}

.info-icon {
  font-size: 1.5rem;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-bg-alt);
  border-radius: 10px;
  flex-shrink: 0;
}

.info-item strong {
  display: block;
  margin-bottom: 2px;
}

.info-item p {
  color: var(--color-text-light);
  font-size: 0.9rem;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  margin-bottom: 16px;
}

.full-width {
  grid-column: 1 / -1;
}

.form-group label {
  font-size: 0.9rem;
  font-weight: 600;
  margin-bottom: 6px;
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 10px 14px;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  font-size: 0.95rem;
  font-family: inherit;
  transition: border-color 0.2s;
  outline: none;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  border-color: var(--color-primary);
}

.form-error {
  color: #c0392b;
  background: #fdecea;
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 0.9rem;
  margin-bottom: 12px;
}

.btn.full-width {
  width: 100%;
}

@media (max-width: 768px) {
  .contact-grid {
    grid-template-columns: 1fr;
  }
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>

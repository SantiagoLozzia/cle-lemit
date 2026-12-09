<template>
  <div class="login-page">
    <div class="login-panel">

      <!-- Panel izquierdo: branding -->
      <div class="brand-panel">
        <div class="brand-content">
          <img src="@/assets/logo_lemit.png" alt="LEMIT" class="brand-logo" />
          <h1 class="brand-title">CLE</h1>
          <p class="brand-subtitle">Circuito Legajo Electrónico</p>
          <div class="brand-divider"></div>
          <p class="brand-institution">Laboratorio de Entrenamiento Multidisciplinario para la Investigación Tecnológica</p>
        </div>
      </div>

      <!-- Panel derecho: formulario -->
      <div class="form-panel">
        <div class="form-inner">
          <h2 class="form-title">Iniciar sesión</h2>
          <p class="form-subtitle">Ingresá tus credenciales para acceder</p>

          <!-- Aviso bloqueo por intentos -->
          <div v-if="esBloqueado" class="alert-bloqueo">
            <i class="bi bi-shield-lock-fill me-2"></i>
            Demasiados intentos fallidos. Podés volver a intentarlo en <strong>{{ tiempoRestante }}</strong>.
          </div>

          <form @submit.prevent="login" novalidate>
            <div class="field-group">
              <label class="field-label" for="username">Usuario</label>
              <div class="input-wrap">
                <i class="bi bi-person input-icon"></i>
                <input
                  ref="usernameRef"
                  v-model="username"
                  type="text"
                  id="username"
                  class="form-control field-input"
                  placeholder="Nombre de usuario"
                  autocomplete="username"
                  :disabled="esBloqueado || isLoading"
                  required
                />
              </div>
            </div>

            <div class="field-group">
              <label class="field-label" for="password">Contraseña</label>
              <div class="input-wrap">
                <i class="bi bi-lock input-icon"></i>
                <input
                  v-model="password"
                  :type="mostrarPassword ? 'text' : 'password'"
                  id="password"
                  class="form-control field-input"
                  placeholder="Contraseña"
                  autocomplete="current-password"
                  :disabled="esBloqueado || isLoading"
                  @keydown="checkCapsLock"
                  @keyup="checkCapsLock"
                  required
                />
                <button type="button" class="toggle-pw" @click="mostrarPassword = !mostrarPassword" tabindex="-1">
                  <i :class="mostrarPassword ? 'bi bi-eye-slash' : 'bi bi-eye'"></i>
                </button>
              </div>
              <div v-if="capsLockActivo" class="caps-warn">
                <i class="bi bi-capslock-fill me-1"></i>Bloq Mayús activado
              </div>
            </div>

            <div v-if="errorMessage" class="alert alert-danger py-2 small mb-3">
              <i class="bi bi-exclamation-circle me-1"></i>{{ errorMessage }}
            </div>

            <button type="submit" class="btn-acceder" :disabled="esBloqueado || isLoading">
              <span v-if="isLoading" class="spinner-border spinner-border-sm me-2"></span>
              <span v-else><i class="bi bi-box-arrow-in-right me-2"></i></span>
              {{ isLoading ? 'Ingresando…' : 'Acceder' }}
            </button>

            <p class="text-center mt-3 mb-0">
              <a href="#" class="forgot-link" @click.prevent="abrirModalOlvide">¿Olvidaste tu contraseña?</a>
            </p>
          </form>

          <p class="version-label">v{{ APP_VERSION }}</p>
        </div>
      </div>

    </div>
  </div>

  <!-- Modal Olvidé mi contraseña -->
  <div class="modal-overlay" v-if="mostrarModalOlvide" @click.self="cerrarModalOlvide">
    <div class="modal-box">

      <div class="modal-header-custom">
        <div class="modal-header-icon"><i class="bi bi-key-fill"></i></div>
        <div class="modal-header-text">
          <h5>Recuperar contraseña</h5>
          <span>Te enviaremos el enlace a tu email registrado</span>
        </div>
        <button class="btn-close btn-close-white ms-auto" @click="cerrarModalOlvide"></button>
      </div>

      <div class="modal-body-custom">

        <!-- Estado: formulario -->
        <template v-if="!olvideMsgOk">
          <p class="modal-hint">Ingresá tu nombre de usuario y, si tiene un email registrado, te llegará el enlace de recuperación en unos minutos.</p>

          <div class="field-group">
            <label class="field-label" for="usernameOlvideInput">Nombre de usuario</label>
            <div class="input-wrap">
              <i class="bi bi-person input-icon"></i>
              <input
                ref="usernameOlvideRef"
                v-model="usernameOlvide"
                type="text"
                id="usernameOlvideInput"
                class="form-control field-input"
                placeholder="Tu usuario"
                autocomplete="username"
                :disabled="enviandoOlvide"
                @keydown.enter.prevent="enviarOlvide"
              />
            </div>
          </div>

          <div v-if="olvideMsgError" class="alert alert-danger py-2 small mb-3">
            <i class="bi bi-exclamation-circle me-1"></i>{{ olvideMsgError }}
          </div>

          <button
            class="btn-acceder"
            :disabled="enviandoOlvide || !usernameOlvide.trim()"
            @click="enviarOlvide"
          >
            <span v-if="enviandoOlvide" class="spinner-border spinner-border-sm me-2"></span>
            <span v-else><i class="bi bi-send me-2"></i></span>
            {{ enviandoOlvide ? 'Enviando…' : 'Enviar enlace' }}
          </button>
        </template>

        <!-- Estado: éxito -->
        <div v-else class="olvide-ok">
          <div class="olvide-ok-icon"><i class="bi bi-envelope-check-fill"></i></div>
          <p class="olvide-ok-title">¡Listo!</p>
          <p class="olvide-ok-text">Si el usuario existe y tiene un email registrado, recibirás el enlace en unos minutos. Revisá también la carpeta de spam.</p>
          <button class="btn-acceder mt-1" @click="cerrarModalOlvide">
            <i class="bi bi-check2 me-2"></i>Entendido
          </button>
        </div>

      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '@/api.js';

const APP_VERSION   = '0.1.0';
const MAX_INTENTOS  = 5;
const BLOQUEO_MIN   = 3;
const STORAGE_KEY   = 'cle_login_throttle';

const router          = useRouter();
const username        = ref('');
const password        = ref('');
const mostrarPassword = ref(false);
const errorMessage    = ref('');
const isLoading       = ref(false);
const capsLockActivo  = ref(false);
const usernameRef     = ref(null);

// — Rate limiting —
const intentosFallidos = ref(0);
const bloqueadoHasta   = ref(0);
const ahora            = ref(Date.now());
let timerInterval      = null;

const esBloqueado = computed(() => bloqueadoHasta.value > ahora.value);

const tiempoRestante = computed(() => {
  const diff = Math.max(0, bloqueadoHasta.value - ahora.value);
  const m = Math.floor(diff / 60000);
  const s = Math.ceil((diff % 60000) / 1000);
  return `${m}:${String(s).padStart(2, '0')}`;
});

const leerThrottle  = () => { try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); } catch { return {}; } };
const guardarThrottle = (d) => localStorage.setItem(STORAGE_KEY, JSON.stringify(d));

const resetThrottle = () => {
  guardarThrottle({ intentos: 0, hasta: 0 });
  intentosFallidos.value = 0;
  bloqueadoHasta.value   = 0;
};

const registrarIntento = () => {
  const state  = leerThrottle();
  const nuevos = (state.intentos || 0) + 1;
  intentosFallidos.value = nuevos;
  if (nuevos >= MAX_INTENTOS) {
    const hasta = Date.now() + BLOQUEO_MIN * 60 * 1000;
    guardarThrottle({ intentos: nuevos, hasta });
    bloqueadoHasta.value = hasta;
  } else {
    guardarThrottle({ intentos: nuevos, hasta: state.hasta || 0 });
  }
};

onMounted(() => {
  const state = leerThrottle();
  if (state.hasta && Date.now() < state.hasta) {
    bloqueadoHasta.value   = state.hasta;
    intentosFallidos.value = state.intentos || 0;
  } else if (state.hasta && Date.now() >= state.hasta) {
    resetThrottle();
  } else {
    intentosFallidos.value = state.intentos || 0;
  }
  timerInterval = setInterval(() => { ahora.value = Date.now(); }, 500);
  usernameRef.value?.focus();
});

onUnmounted(() => clearInterval(timerInterval));

// — Caps Lock —
const checkCapsLock = (e) => {
  if (e.getModifierState) capsLockActivo.value = e.getModifierState('CapsLock');
};

// — Modal olvidé contraseña —
const mostrarModalOlvide = ref(false);
const usernameOlvide     = ref('');
const enviandoOlvide     = ref(false);
const olvideMsgOk        = ref(false);
const olvideMsgError     = ref('');
const usernameOlvideRef  = ref(null);

const abrirModalOlvide = () => {
  usernameOlvide.value  = username.value;
  olvideMsgOk.value     = false;
  olvideMsgError.value  = '';
  mostrarModalOlvide.value = true;
  setTimeout(() => usernameOlvideRef.value?.focus(), 60);
};

const cerrarModalOlvide = () => { mostrarModalOlvide.value = false; };

const enviarOlvide = async () => {
  if (!usernameOlvide.value.trim() || enviandoOlvide.value) return;
  olvideMsgError.value = '';
  enviandoOlvide.value = true;
  try {
    await api.post('/auth/forgot_password/', { username: usernameOlvide.value.trim() });
    olvideMsgOk.value = true;
  } catch {
    olvideMsgError.value = 'No se pudo enviar el correo. Intentá de nuevo más tarde.';
  } finally {
    enviandoOlvide.value = false;
  }
};

// — Login —
async function login() {
  if (esBloqueado.value || isLoading.value) return;
  isLoading.value    = true;
  errorMessage.value = '';
  try {
    const res = await api.post('/auth/', { username: username.value, password: password.value });
    if (res.data?.access) {
      resetThrottle();
      sessionStorage.setItem('token',         res.data.access);
      if (res.data.refresh) sessionStorage.setItem('refresh_token', res.data.refresh);
      sessionStorage.setItem('username',      username.value);
      sessionStorage.setItem('role',          res.data.role);
      sessionStorage.setItem('area_tematica', res.data.area_tematica);
      sessionStorage.setItem('first_name',    res.data.first_name);
      sessionStorage.setItem('last_name',     res.data.last_name);
      api.defaults.headers.common['Authorization'] = `Bearer ${res.data.access}`;
      window.dispatchEvent(new CustomEvent('auth-changed'));
      router.push('/');
    } else {
      errorMessage.value = 'No se recibió el token de acceso.';
    }
  } catch (error) {
    if (!error.response) {
      errorMessage.value = 'No se pudo conectar con el servidor. Verificá tu conexión.';
    } else if (error.response.status === 429) {
      errorMessage.value = 'Demasiados intentos. Esperá unos minutos antes de volver a intentarlo.';
      bloqueadoHasta.value = Date.now() + BLOQUEO_MIN * 60 * 1000;
    } else {
      registrarIntento();
      if (esBloqueado.value) {
        errorMessage.value = `Demasiados intentos fallidos. La cuenta quedó bloqueada ${BLOQUEO_MIN} minutos.`;
      } else {
        const restantes = MAX_INTENTOS - intentosFallidos.value;
        errorMessage.value = 'Usuario o contraseña incorrectos.';
        if (restantes <= 2) {
          errorMessage.value += ` (${restantes} intento${restantes !== 1 ? 's' : ''} antes del bloqueo)`;
        }
      }
    }
  } finally {
    isLoading.value = false;
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  background-image: url('@/assets/edificioviejo.jpg');
  background-size: cover;
  background-position: center 55%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  position: relative;
}
.login-page::before {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.28);
}

.login-panel {
  position: relative;
  z-index: 1;
  display: flex;
  width: 100%;
  max-width: 860px;
  min-height: 520px;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
}

/* Panel izquierdo */
.brand-panel {
  flex: 1;
  background: linear-gradient(160deg, rgba(1,79,115,0.88) 0%, rgba(2,98,144,0.88) 60%, rgba(2,130,190,0.88) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 36px;
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
}
.brand-content { text-align: center; color: white; }
.brand-logo {
  display: block;
  height: 70px;
  object-fit: contain;
  margin: 0 auto 24px;
  filter: brightness(0) invert(1);
  opacity: 0.9;
}
.brand-title { font-size: 3rem; font-weight: 800; letter-spacing: 4px; margin: 0; line-height: 1; }
.brand-subtitle { font-size: 0.9rem; opacity: 0.85; margin: 6px 0 20px; letter-spacing: 0.5px; }
.brand-divider { width: 40px; height: 2px; background: rgba(255,255,255,0.4); margin: 0 auto 20px; border-radius: 2px; }
.brand-institution { font-size: 0.75rem; opacity: 0.65; line-height: 1.5; max-width: 220px; margin: 0 auto; }

/* Panel derecho */
.form-panel {
  flex: 1;
  background: rgba(255,255,255,0.86);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 40px;
}
.form-inner { width: 100%; max-width: 320px; }

.form-title { font-size: 1.6rem; font-weight: 700; color: #1a1a2e; margin-bottom: 4px; }
.form-subtitle { font-size: 0.85rem; color: #888; margin-bottom: 24px; }

/* Alerta bloqueo */
.alert-bloqueo {
  background: #fff3cd;
  border: 1px solid #ffc107;
  border-radius: 8px;
  padding: 10px 14px;
  font-size: 0.83rem;
  color: #664d03;
  margin-bottom: 18px;
  display: flex;
  align-items: center;
}

.field-group { margin-bottom: 16px; }

.field-label {
  font-size: 0.82rem;
  font-weight: 600;
  color: #444;
  margin-bottom: 6px;
  display: block;
  text-align: left;
}

.input-wrap { position: relative; display: flex; align-items: center; }

.input-icon { position: absolute; left: 12px; color: #aaa; font-size: 1rem; pointer-events: none; }

.field-input {
  padding-left: 36px;
  padding-right: 36px;
  border-radius: 8px;
  border: 1.5px solid #e0e0e0;
  font-size: 0.9rem;
  height: 42px;
  width: 100%;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.field-input:focus {
  border-color: #026290;
  box-shadow: 0 0 0 3px rgba(2,98,144,0.12);
  outline: none;
}
.field-input:disabled { background: #f5f5f5; }

.toggle-pw {
  position: absolute; right: 10px;
  background: none; border: none; color: #aaa;
  cursor: pointer; padding: 4px; font-size: 1rem; line-height: 1;
}
.toggle-pw:hover { color: #555; }

/* Caps Lock */
.caps-warn {
  font-size: 0.75rem;
  color: #b45309;
  margin-top: 5px;
  display: flex;
  align-items: center;
}

.btn-acceder {
  width: 100%;
  height: 44px;
  background: #026290;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s, transform 0.1s;
  margin-top: 4px;
}
.btn-acceder:hover:not(:disabled) { background: #014f73; }
.btn-acceder:active:not(:disabled) { transform: scale(0.98); }
.btn-acceder:disabled { opacity: 0.65; cursor: not-allowed; }

.forgot-link { font-size: 0.82rem; color: #026290; text-decoration: none; }
.forgot-link:hover { text-decoration: underline; }

.version-label {
  font-size: 0.72rem;
  color: #bbb;
  text-align: center;
  margin-top: 24px;
  margin-bottom: 0;
}

/* Modal */
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.5);
  z-index: 2000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
}
.modal-box {
  background: #fff;
  border-radius: 14px;
  width: 100%;
  max-width: 400px;
  box-shadow: 0 12px 48px rgba(0,0,0,0.3);
  overflow: hidden;
}

.modal-header-custom {
  background: linear-gradient(135deg, #014f73 0%, #026290 60%, #0282be 100%);
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 14px;
}
.modal-header-icon {
  width: 42px; height: 42px;
  background: rgba(255,255,255,0.15);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.1rem;
  color: white;
  flex-shrink: 0;
}
.modal-header-text h5 { margin: 0; font-size: 1rem; font-weight: 700; color: white; }
.modal-header-text span { font-size: 0.75rem; color: rgba(255,255,255,0.75); }

.modal-body-custom { padding: 24px; }

.modal-hint { font-size: 0.83rem; color: #666; margin-bottom: 20px; line-height: 1.5; }

/* Modal éxito */
.olvide-ok {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 8px 0 4px;
}
.olvide-ok-icon {
  font-size: 2.4rem;
  color: #026290;
  margin-bottom: 12px;
}
.olvide-ok-title { font-size: 1.1rem; font-weight: 700; color: #1a1a2e; margin-bottom: 8px; }
.olvide-ok-text { font-size: 0.83rem; color: #666; line-height: 1.55; margin-bottom: 12px; }

/* Responsive */
@media (max-width: 600px) {
  .login-panel { flex-direction: column; min-height: unset; }
  .brand-panel { padding: 32px 24px; }
  .brand-title { font-size: 2rem; }
  .form-panel { padding: 32px 24px; }
}
</style>

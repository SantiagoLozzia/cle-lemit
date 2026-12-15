<template>
  <div>
    <template v-if="!isLoginPage">
      <HeaderComponent class="header-fixed" />
      <HorizontalMenu :user-permissions="userPermissions" class="menu-fixed" />
    </template>
    <div :class="isLoginPage ? '' : 'content-wrapper'">
      <router-view></router-view>
    </div>

    <!-- Warning de inactividad -->
    <div v-if="showSessionWarning" class="session-warning-overlay">
      <div class="session-warning-box">
        <i class="bi bi-clock-history session-warning-icon"></i>
        <h5 class="session-warning-title">¿Seguís ahí?</h5>
        <p class="session-warning-msg">La sesión se cerrará por inactividad en</p>
        <div class="session-warning-countdown">{{ warningSecondsLeft }}s</div>
        <div class="session-warning-btns">
          <button class="btn-ses-continuar" @click="continuarSesion">Continuar sesión</button>
          <button class="btn-ses-cerrar" @click="cerrarSesion">Cerrar sesión</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import api from '@/api.js';
import HeaderComponent from './components/HeaderComponent.vue';
import HorizontalMenu from './components/HorizontalMenu.vue';

const IDLE_TIMEOUT_MS = 15 * 60 * 1000; // 15 min → cierra sesión
const WARN_BEFORE_MS  =  2 * 60 * 1000; //  2 min antes → muestra warning

export default {
  name: 'App',
  components: { HeaderComponent, HorizontalMenu },
  setup() {
    const userPermissions = ref({ option1: true, option2: false });
    const router = useRouter();
    const route  = useRoute();
    const isLoginPage = computed(() => route.path === '/userlogin');

    const showSessionWarning = ref(false);
    const warningSecondsLeft = ref(0);
    let warningInterval = null;

    const cerrarSesion = () => {
      clearInterval(warningInterval);
      showSessionWarning.value = false;
      sessionStorage.removeItem('token');
      sessionStorage.removeItem('refresh_token');
      sessionStorage.removeItem('role');
      sessionStorage.removeItem('lastActivity');
      router.push('/userlogin');
    };

    const registrarActividad = () => {
      sessionStorage.setItem('lastActivity', Date.now().toString());
      // Si el warning estaba visible y el usuario vuelve a interactuar, cerrarlo
      if (showSessionWarning.value) {
        clearInterval(warningInterval);
        showSessionWarning.value = false;
      }
    };

    const tryRefreshToken = async () => {
      const refreshToken = sessionStorage.getItem('refresh_token');
      if (!refreshToken) return;
      try {
        const res = await api.post('/auth/token/refresh/', { refresh: refreshToken });
        if (res.data?.access) {
          sessionStorage.setItem('token', res.data.access);
          api.defaults.headers.common['Authorization'] = `Bearer ${res.data.access}`;
        }
      } catch { /* si falla, el token actual sigue siendo válido un rato */ }
    };

    const continuarSesion = () => {
      clearInterval(warningInterval);
      showSessionWarning.value = false;
      registrarActividad();
      tryRefreshToken();
    };

    const startWarningCountdown = () => {
      warningSecondsLeft.value = Math.round(WARN_BEFORE_MS / 1000);
      clearInterval(warningInterval);
      warningInterval = setInterval(() => {
        warningSecondsLeft.value--;
        if (warningSecondsLeft.value <= 0) {
          clearInterval(warningInterval);
          cerrarSesion();
        }
      }, 1000);
    };

    const checkInactividad = () => {
      const token = sessionStorage.getItem('token');
      if (!token) return;
      const ultimaActividad = parseInt(sessionStorage.getItem('lastActivity') || '0');
      const elapsed = Date.now() - ultimaActividad;
      if (elapsed >= IDLE_TIMEOUT_MS) {
        cerrarSesion();
      } else if (elapsed >= IDLE_TIMEOUT_MS - WARN_BEFORE_MS && !showSessionWarning.value) {
        showSessionWarning.value = true;
        startWarningCountdown();
      }
    };

    const checkTokenExpiry = () => {
      const token = sessionStorage.getItem('token');
      if (!token) return;
      try {
        const expiryTime = JSON.parse(atob(token.split('.')[1])).exp;
        // Si el token expira en < 3 min, intentar renovarlo silenciosamente
        if (expiryTime * 1000 - Date.now() < 3 * 60 * 1000) {
          tryRefreshToken();
        }
        if (Date.now() >= expiryTime * 1000) {
          cerrarSesion();
        }
      } catch {
        cerrarSesion();
      }
    };

    const EVENTOS_ACTIVIDAD = ['click', 'keydown', 'touchstart', 'mousemove'];
    let intervaloCheck = null;

    const clearRowSelection = () => {
      document.querySelectorAll('tr.row-selected').forEach(r => r.classList.remove('row-selected'));
    };
    const handleRowSelection = (e) => {
      const tr = e.target.closest('tbody tr');
      if (!tr) { clearRowSelection(); return; }
      clearRowSelection();
      tr.classList.add('row-selected');
    };
    const handleEscDeselect = (e) => {
      if (e.key === 'Escape') clearRowSelection();
    };

    // Cierre unificado de modales: Esc siempre; click afuera solo si no hay campos editables.
    const MODAL_SELECTOR = '.modal.show, .modal-backdrop-custom, .modal-overlay';
    const CLOSE_SELECTOR = '.modal-header .btn-close, .modal-detalle-header .btn-close, .modal-header-custom .btn-close';
    const CAMPOS_EDITABLES = 'input:not([type=hidden]):not([readonly]):not([disabled]), textarea:not([readonly]):not([disabled]), select:not([disabled])';
    let mousedownEnFondo = false;

    const modalSuperior = () => {
      let top = null;
      let topZ = -Infinity;
      document.querySelectorAll(MODAL_SELECTOR).forEach(el => {
        if (el.getClientRects().length === 0) return;
        const z = parseInt(getComputedStyle(el).zIndex, 10) || 0;
        if (z >= topZ) { top = el; topZ = z; }
      });
      return top;
    };
    const cerrarModalSuperior = (modal) => {
      const btn = modal.querySelector(CLOSE_SELECTOR);
      if (btn && !btn.disabled) btn.click();
    };
    const handleEscModal = (e) => {
      if (e.key !== 'Escape' || e.defaultPrevented || e.isComposing) return;
      const modal = modalSuperior();
      if (modal) cerrarModalSuperior(modal);
    };
    const handleModalMouseDown = (e) => {
      const modal = modalSuperior();
      mousedownEnFondo = !!modal && e.target === modal;
    };
    const handleModalClick = (e) => {
      const modal = modalSuperior();
      const empezoEnFondo = mousedownEnFondo;
      mousedownEnFondo = false;
      if (!modal || e.target !== modal || !empezoEnFondo) return;
      if (e.clientX >= modal.clientWidth || e.clientY >= modal.clientHeight) return;
      if (modal.querySelector(CAMPOS_EDITABLES)) return;
      cerrarModalSuperior(modal);
    };

    onMounted(() => {
      document.title = "Circuito Legajo Electronico";
      registrarActividad();
      EVENTOS_ACTIVIDAD.forEach(ev =>
        document.addEventListener(ev, registrarActividad, { passive: true })
      );
      checkTokenExpiry();
      intervaloCheck = setInterval(() => {
        checkTokenExpiry();
        checkInactividad();
      }, 30000); // cada 30s para mayor precisión en el warning
      document.addEventListener('click', handleRowSelection);
      document.addEventListener('keydown', handleEscDeselect);
      document.addEventListener('keydown', handleEscModal);
      document.addEventListener('mousedown', handleModalMouseDown);
      document.addEventListener('click', handleModalClick);
    });

    onUnmounted(() => {
      EVENTOS_ACTIVIDAD.forEach(ev =>
        document.removeEventListener(ev, registrarActividad)
      );
      clearInterval(intervaloCheck);
      clearInterval(warningInterval);
      document.removeEventListener('click', handleRowSelection);
      document.removeEventListener('keydown', handleEscDeselect);
      document.removeEventListener('keydown', handleEscModal);
      document.removeEventListener('mousedown', handleModalMouseDown);
      document.removeEventListener('click', handleModalClick);
    });

    return {
      userPermissions,
      isLoginPage,
      showSessionWarning,
      warningSecondsLeft,
      continuarSesion,
      cerrarSesion,
    };
  },
};
</script>

<style>
@import "~bootstrap-icons/font/bootstrap-icons.css";

html {
  font-size: 81.25%; /* equivale a 13px en base 16px; escala con DPI del sistema */
}

body {
  background-color: #cccccc !important;
}

.header-fixed {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  z-index: 1000;
}

.menu-fixed {
  position: fixed;
  top: 52px;
  left: 0;
  width: 100%;
  z-index: 999;
}

.content-wrapper {
  margin-top: 92px;
  padding: 8px 20px 10px;
  width: 100%;
  box-sizing: border-box;
  height: calc(100vh - 92px);
  overflow-y: auto;
  scrollbar-gutter: stable;
}


.table {
    background-color: white;
    box-shadow: 0 2px 4px 0 rgba(0, 0, 0, 0.4);
}

.table td {
    padding: 6px 10px;
    vertical-align: middle;
    text-align: center;
}

.table th {
  background-color: #026290 !important;
  /* background-color: #557A95 !important; */
  color: white !important;
}

.table th.sortable {
  cursor: pointer;
  user-select: none;
}
.table th.sortable:hover {
  filter: brightness(1.18);
}
.sort-icon {
  font-size: 0.72em;
  opacity: 0.75;
  margin-left: 3px;
}
tr.row-selected td {
  background-color: #cce8f4 !important;
}

.custom-shadow-btn {
  box-shadow: 0 2px 4px 0 rgba(0, 0, 0, 0.4);
}

.btn-toolbar {
  height: 36px !important;
  font-size: 0.84rem;
  display: inline-flex !important;
  align-items: center;
  box-shadow: none !important;
}

.fecha-columna {
  white-space: nowrap; /* Evita que el contenido de la columna se divida en múltiples líneas */
  overflow: hidden; /* Oculta el contenido excedente */
  text-overflow: ellipsis; /* Agrega puntos suspensivos (...) al final del texto que no se muestra */
}

.bi {
  font-size: 18px;
}

.modal {
  display: none;
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  text-align: left;
  background-color: rgba(0, 0, 0, 0.5);
  overflow: auto;
}

.modal-header {
  background-color: white;
  color: #026290;
  padding: 16px 20px;
  border-bottom: 3px solid #026290;
}

.modal-header .modal-title,
.modal-header h1,
.modal-header h4,
.modal-header h5 {
  color: #026290;
  font-size: 20px;
  font-weight: 600;
  line-height: 1.3;
  margin: 0;
  letter-spacing: 0.3px;
}

.modal-logo {
  width: 100%;
  height: 80px;
  background-image: url('@/assets/membrete_lemit.jpeg');
                    /* url('@/assets/logo_cic_modal.png'),  */
                    /* url('@/assets/logo_ministerio_modal.png'), */
                    /* url('@/assets/logo_pba_modal.png'); */
  background-size: contain; 
  background-repeat: no-repeat; 
  background-position: center; 
  margin-right: 10px; /* Espacio entre los logos y el título */
}

.modal.show {
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-dialog-a4 {
  width: 210mm;
  max-width: 100%;
  max-height: 90vh;
  margin: auto;
}

.modal-dialog-budget {
  width: min(95vw, 1200px);
  max-height: 90vh;
  margin: auto;
}

.modal-dialog-budget .modal-content {
  width: 100%;
  display: flex;
  flex-direction: column;
  max-height: 90vh;
}

.modal-dialog-budget .modal-body {
  overflow-y: auto;
  flex: 1;
}

.modal-dialog {
  max-width: 440px;
  width: calc(100% - 2rem);
  margin: auto;
}

.modal-dialog-md {
  max-width: 660px;
}

.modal-content {
  /* background-color: blue; */
  padding: 1.25rem;
  border: 1px solid #888;
  width: 100%;
  margin-bottom: 1.875rem;
  text-align: left;
}

.modal-footer-a4 {
  display: flex;
  justify-content: space-between; /* Para separar la imagen de los botones */
  align-items: center; /* Para alinear verticalmente los elementos */
  padding: 1rem;
  border-top: 1px solid #dee2e6;
}

.modal-footer-a4 .footer-image {
  width: 100%;
  height: 80px;
  background-image: url('@/assets/pie_pagina_lemit.jpeg'); /* Ruta a la imagen */
  background-size: contain; /* Asegura que la imagen se ajuste dentro del contenedor */
  background-repeat: no-repeat; /* Evita que la imagen se repita */
  background-position: center; /* Centra la imagen en el contenedor */
}

.modal-footer-a4 .btn {
  margin-left: 0.5rem;
}

.modal-footer {
  padding: 12px 16px;
  gap: 8px;
}
.modal-footer .btn {
  flex: 1;
  min-width: 0;
}

.modal-dialog-a4 .modal-content {
  width: 100%;
  display: flex;
  flex-direction: column;
  max-height: 90vh;
}

.modal-dialog-a4 .modal-body {
  overflow-y: auto;
  flex: 1;
}

@media print {
  .modal-dialog-a4 {
    max-height: none;
  }
  .modal-dialog-a4 .modal-content {
    max-height: none;
  }
  .modal-dialog-a4 .modal-body {
    overflow-y: visible;
  }

  #mostrarModalPresupuesto.show,
  #mostrarModalPresupuesto.show * { visibility: visible; }

  #mostrarModalPresupuesto.show {
    position: fixed;
    top: 0; left: 0;
    width: 100%;
    background: white;
    z-index: 9999;
    display: block !important;
  }

  #mostrarModalPresupuesto .no-print { display: none !important; visibility: hidden; }

  #mostrarModalPresupuesto.show .modal-dialog-a4 {
    box-shadow: none;
    margin: 0;
    max-width: 100%;
    width: 100%;
    height: 100vh;
    display: flex;
    flex-direction: column;
  }

  #mostrarModalPresupuesto.show .modal-content {
    flex: 1;
    display: flex;
    flex-direction: column;
    height: 100%;
  }

  #mostrarModalPresupuesto.show .modal-body {
    flex: 1;
    padding: 20px 30px 120px 30px;
    overflow: visible;
  }

  #mostrarModalPresupuesto.show .modal-footer-a4 {
    position: fixed;
    bottom: 0; left: 0;
    width: 100%;
  }

  #mostrarModalPresupuesto.show .modal-logo,
  #mostrarModalPresupuesto.show .footer-image {
    print-color-adjust: exact;
    -webkit-print-color-adjust: exact;
    visibility: visible !important;
  }
}

#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-align: center;
  color: #2c3e50;
  margin-top: 10px;
}

.alert-success,
.alert-danger {
  position: fixed !important;
  top: 97px;
  left: 50%;
  transform: translateX(-50%);
  width: auto;
  min-width: 300px;
  max-width: 520px;
  z-index: 1200;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.18);
  border-radius: 8px !important;
  text-align: center;
  padding: 12px 24px;
}

.form-select {
  font-size: 16px;
  padding: 6px;
  border: 1px solid #ced4da;
  border-radius: 5px;
  width: 100%;
  appearance: none;
  padding-right: 2.25rem; /* Espaciado para el ícono */
}

/* Espaciado para el ícono de flecha en el desplegable */
.form-select::after {
  content: '\25BC'; /* Código de la flecha hacia abajo */
  position: absolute;
  right: 10px; 
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none; 
}

.form-select:focus {
  border-color: #007bff;
  box-shadow: 0 0 0 0.25rem rgba(0, 123, 255, 0.25);
}

/* ── Session warning ───────────────────────────────────────── */
.session-warning-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
}
.session-warning-box {
  background: #fff;
  border-radius: 12px;
  padding: 32px 36px;
  text-align: center;
  max-width: 320px;
  width: calc(100% - 40px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.22);
}
.session-warning-icon {
  font-size: 2.4rem;
  color: #f59e0b;
  margin-bottom: 10px;
}
.session-warning-title {
  font-weight: 700;
  color: #212529;
  margin-bottom: 6px;
}
.session-warning-msg {
  font-size: 0.88rem;
  color: #6c757d;
  margin-bottom: 4px;
}
.session-warning-countdown {
  font-size: 2rem;
  font-weight: 800;
  color: #dc3545;
  margin-bottom: 20px;
  font-variant-numeric: tabular-nums;
}
.session-warning-btns {
  display: flex;
  gap: 10px;
}
.btn-ses-continuar {
  flex: 1;
  background: #026290;
  color: #fff;
  border: none;
  border-radius: 6px;
  padding: 9px 16px;
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s;
}
.btn-ses-continuar:hover { background: #014f73; }
.btn-ses-cerrar {
  flex: 1;
  background: #fff;
  color: #6c757d;
  border: 1px solid #dee2e6;
  border-radius: 6px;
  padding: 9px 16px;
  font-size: 0.88rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
}
.btn-ses-cerrar:hover { background: #f8f9fa; border-color: #adb5bd; }

</style>

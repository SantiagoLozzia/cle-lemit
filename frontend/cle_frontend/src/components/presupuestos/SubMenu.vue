<template>
  <div id="app">
    <nav>
      <router-link to="/presupuestos/nuevos" class="router-link-item" :class="{ active: isRouteActive('/presupuestos/nuevos') || isRouteActive('/') }">
        <div @click="navigateTo('Nuevos')">Nuevos</div>
      </router-link>
      <router-link to="/presupuestos/aceptados" class="router-link-item" :class="{ active: isRouteActive('/presupuestos/aceptados') }">
        <div @click="navigateTo('Aceptados')">Aceptados</div>
      </router-link>
      <router-link to="/presupuestos/descartados" class="router-link-item" :class="{ active: isRouteActive('/presupuestos/descartados') }">
        <div @click="navigateTo('Descartados')">Descartados</div>
      </router-link>
      <router-link to="/presupuestos/historial" class="router-link-item" :class="{ active: isRouteActive('/presupuestos/historial') }">
        <div @click="navigateTo('Historial')">Historial</div>
      </router-link>
    </nav>
  </div>
</template>

<script>
export default {
  methods: {
    navigateTo(item) {
      // Cambiar la ruta solo si no está ya en la página correspondiente
      if (this.$route.path !== '/' + item.toLowerCase()) {
        this.$router.push('/' + item.toLowerCase());
      }
    },
    isRouteActive(route) {
      return this.$route.matched.some(record => record.path === route);
    },
  },
};
</script>

<style scoped>
nav {
  background-color: #fff;
  border-bottom: 1px solid #dee2e6;
  display: flex;
  height: 36px;
  align-items: stretch;
  position: sticky;
  top: 0;
  z-index: 10;
}

.router-link-item {
  list-style-type: none;
  padding: 0;
  margin: 0;
  display: flex;
}

.router-link-item a {
  text-decoration: none;
  display: flex;
  height: 100%;
}

.router-link-item div {
  color: #6c757d;
  padding: 0 14px;
  display: flex;
  align-items: center;
  cursor: pointer;
  font-size: 0.84rem;
  border-bottom: 2px solid transparent;
  white-space: nowrap;
}

.router-link-item div:hover {
  color: #026290;
  border-bottom-color: rgba(2,98,144,0.4);
}

.active div {
  color: #026290;
  font-weight: 600;
  border-bottom: 2px solid #026290;
  background-color: transparent;
}

.router-link-item a.router-link-exact-active {
  text-decoration: none !important;
}

a {
  color: transparent;
}
</style>

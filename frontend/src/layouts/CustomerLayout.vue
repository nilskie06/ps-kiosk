<template>
  <div class="kiosk-shell">
    <!-- Touchscreen Navigation Bar -->
    <header class="kiosk-header">
      <div class="brand">
        <h2 class="title">🖨️ Self-Service Print & Scan Station</h2>
      </div>
      <div class="status-bar">
        <span class="badge badge-online">● Ready</span>
        <router-link to="/admin/login" class="admin-link">⚙️ Admin</router-link>
      </div>
    </header>

    <!-- Main Dynamic Content -->
    <main class="kiosk-body">
      <router-view />
    </main>

    <!-- Footer Status / Help bar -->
    <footer class="kiosk-footer">
      <p>Touchscreen Self-Service Terminal • Insert exact coins or use supported payment</p>
    </footer>
  </div>
</template>

<style scoped>
.kiosk-shell {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}
.brand .title {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-main);
}
.status-bar {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}
.admin-link {
  color: var(--text-muted);
  text-decoration: none;
  font-weight: 600;
  font-size: 0.95rem;
}
.kiosk-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 2.5rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}
.kiosk-footer {
  text-align: center;
  padding: 1.25rem;
  color: var(--text-muted);
  font-size: 0.9rem;
  border-top: 1px solid var(--border);
  background: var(--bg-card);
}

@media (max-width: 640px) {
  .kiosk-body {
    padding: 1.25rem 1rem;
  }
  .brand .title {
    font-size: 1.15rem;
  }
  .status-bar {
    gap: 0.75rem;
  }
}
</style>

<template>
  <div class="users-container">
    <h2>👥 Operator Accounts</h2>
    <div class="kiosk-card">
      <table class="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Username</th>
            <th>Role</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>1</td>
            <td><strong>admin</strong></td>
            <td>Administrator</td>
            <td><span class="badge badge-online">Active</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.users-container { display: flex; flex-direction: column; gap: 2rem; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th, .data-table td { padding: 1rem; text-align: left; border-bottom: 1px solid var(--border); }
</style>

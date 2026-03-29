import { defineStore } from "pinia"


export const useAuthStore = defineStore("auth", {
  state: () => ({
    user: null,
    access: "",
    refresh: "",
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.access && state.user),
  },
  actions: {
    bootstrap() {
      const storedUser = localStorage.getItem("todo-user")
      this.user = storedUser ? JSON.parse(storedUser) : null
      this.access = localStorage.getItem("todo-access-token") || ""
      this.refresh = localStorage.getItem("todo-refresh-token") || ""
    },
    setSession({ user, access, refresh }) {
      this.user = user
      this.access = access
      this.refresh = refresh
      localStorage.setItem("todo-user", JSON.stringify(user))
      localStorage.setItem("todo-access-token", access)
      localStorage.setItem("todo-refresh-token", refresh)
    },
    clearSession() {
      this.user = null
      this.access = ""
      this.refresh = ""
      localStorage.removeItem("todo-user")
      localStorage.removeItem("todo-access-token")
      localStorage.removeItem("todo-refresh-token")
    },
  },
})

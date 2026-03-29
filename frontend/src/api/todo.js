import client from "./client"


export const fetchTodos = (params) => client.get("/todos/", { params })
export const fetchTodoDetail = (id) => client.get(`/todos/${id}/`)
export const createTodo = (payload) => client.post("/todos/", payload)
export const updateTodo = (id, payload) => client.put(`/todos/${id}/`, payload)
export const deleteTodo = (id) => client.delete(`/todos/${id}/`)
export const completeTodo = (id) => client.patch(`/todos/${id}/complete/`)
export const restoreTodo = (id) => client.patch(`/todos/${id}/restore/`)

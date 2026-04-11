import client from "./client"


export const chatWithAssistant = (payload) => client.post("/assistant/chat/", payload)

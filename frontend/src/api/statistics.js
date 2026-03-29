import client from "./client"


export const fetchOverview = () => client.get("/statistics/overview/")

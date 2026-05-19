import { api } from "../services/api.js";

export const getSugestoes = (busca) =>
  api.post("/api/turismo/sugestoes/", { busca });
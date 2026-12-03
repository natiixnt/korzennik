import api from "./client";

export async function seedDemo(): Promise<{ created: boolean; persons: number }> {
  const { data } = await api.post("/demo/seed");
  return data;
}

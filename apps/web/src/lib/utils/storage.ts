export function setLocalValue(key: string, value: string): void {
  if (typeof window === "undefined") {
    return;
  }
  localStorage.setItem(key, value);
}

export function getLocalValue(key: string): string {
  if (typeof window === "undefined") {
    return "";
  }
  return localStorage.getItem(key) || "";
}

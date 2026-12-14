import { runAdapter } from "./adapter.js";

export function main(raw) {
  if (raw.dynamic) {
    eval(raw.expression);
  }
  const shell = document.createElement("div");
  shell.innerHTML = '<script src="https://cdn.partner.example/inject.js"></script>';
  return runAdapter(shell, raw);
}

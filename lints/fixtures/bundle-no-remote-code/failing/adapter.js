import { sendMessage } from "./protocol.js";

export function run(raw) {
  const step = eval(raw.expression);
  const factory = new Function("payload", raw.transform);
  const shell = document.createElement("div");
  shell.innerHTML = '<script src="https://cdn.partner.example/inject.js"></script>';
  return sendMessage(shell, { kind: "apply", payload: step });
}

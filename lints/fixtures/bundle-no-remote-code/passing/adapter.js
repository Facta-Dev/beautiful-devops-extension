import { sendMessage } from "./protocol.js";
import { selectors } from "./selectors.generated.js";

export async function refresh(target) {
  const response = await fetch("https://api.heimdall.example/v1/selectors", {
    credentials: "omit",
  });
  const payload = await response.json();
  return sendMessage(target, { kind: "apply", payload });
}

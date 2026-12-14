import { sendMessage } from "./protocol.js";

export function start(target) {
  return sendMessage(target, { kind: "start" });
}
//# sourceMappingURL=ext.bundle.js.map

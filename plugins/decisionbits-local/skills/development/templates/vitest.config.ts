// Example of CONFIG with «CORREDOR: vitest» (development kit): it goes in the acceptance tests folder
// (tests/aceptacion/vitest.config.ts) and reads nothing from outside it. envDir: the root's .env files do not come in.
// If package.json does not carry "type": "module", it works the same named vitest.config.mts.
import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

const aqui = fileURLToPath(new URL(".", import.meta.url));

export default defineConfig({
  envDir: aqui,
  test: { dir: aqui }, // dir: the control passes «--root .»
});

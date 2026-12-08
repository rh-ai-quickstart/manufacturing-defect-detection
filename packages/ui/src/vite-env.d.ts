// Vite injects these values at build/runtime configuration time.
/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_VLLM_ENDPOINT?: string;
  readonly VITE_VLLM_MODEL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

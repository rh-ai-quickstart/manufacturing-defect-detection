/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_VLLM_ENDPOINT?: string;
  readonly VITE_VLLM_MODEL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

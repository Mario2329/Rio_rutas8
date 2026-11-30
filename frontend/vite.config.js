import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'

const modeloT08 = fileURLToPath(new URL('../ml/teachable-machine/modelos/tensorflowjs/', import.meta.url))

export default defineConfig({
  plugins: [react()],
  resolve: { alias: { '@modelo-t08': modeloT08 } },
  server: {
    port: 5173,
    fs: { allow: [fileURLToPath(new URL('.', import.meta.url)), modeloT08] },
  },
})

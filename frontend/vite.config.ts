import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { existsSync, readFileSync } from 'fs'
import { resolve } from 'path'
import type { Connect } from 'vite'

const projectRoot = resolve(__dirname, '..')

const rootFiles: Record<string, string> = {
  '/1.txt': resolve(projectRoot, '1.txt'),
  '/1.xlsx': resolve(projectRoot, '1.xlsx'),
}

function serveRootDataFiles(): import('vite').Plugin {
  return {
    name: 'serve-root-data-files',
    configureServer(server) {
      for (const [url, filePath] of Object.entries(rootFiles)) {
        server.middlewares.use(url, ((_req, res, next) => {
          if (!existsSync(filePath)) {
            next()
            return
          }
          const type = url.endsWith('.xlsx')
            ? 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            : 'text/plain; charset=utf-8'
          res.setHeader('Content-Type', type)
          res.end(readFileSync(filePath))
        }) as Connect.NextHandleFunction)
      }
    },
  }
}

export default defineConfig({
  plugins: [vue(), serveRootDataFiles()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})

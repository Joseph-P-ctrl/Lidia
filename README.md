# Web Lidia Sánchez Freyre (FastAPI)

Sitio web en FastAPI con diseño místico, servicios, precios y botón directo para separar citas por WhatsApp.

## 1) Ejecutar en local

1. Crea y activa entorno virtual (opcional pero recomendado):

   **PowerShell:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Instala dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

3. Inicia el servidor:

   ```powershell
   uvicorn main:app --reload
   ```

4. Abre en tu navegador:

   ```
   http://127.0.0.1:8000
   ```

## 2) Publicar en Vercel

1. Instala Vercel CLI (si no la tienes):

   ```powershell
   npm i -g vercel
   ```

2. Inicia sesión:

   ```powershell
   vercel login
   ```

3. Desde la carpeta del proyecto, despliega:

   ```powershell
   vercel
   ```

4. Para producción:

   ```powershell
   vercel --prod
   ```

## 3) Cambiar servicios o precios

Edita la lista `services` en:

- `api/index.py`

El botón de WhatsApp está configurado con el número:

- `954 837 316` (formato internacional en enlace: `51954837316`)

## 4) Seguridad aplicada

La web ahora tiene medidas de seguridad activas:

- Cabeceras de seguridad HTTP (`CSP`, `X-Frame-Options`, `nosniff`, etc.).
- Límite de solicitudes al chat (`/chat`) para reducir abuso o bots.
- Validación estricta del mensaje del chat (longitud y limpieza de caracteres).
- Restricción de hosts permitidos y CORS configurado para origenes controlados.

## 5) Auto-guardado a GitHub (automático)

Se agregó un script que detecta cambios y los sube automáticamente al repositorio:

- Script: `scripts/auto_backup_to_github.ps1`
- Tarea VS Code: `Auto backup GitHub`

### Opción A: desde VS Code

1. Abre `Run Task`.
2. Ejecuta la tarea **Auto backup GitHub**.
3. El proceso queda en segundo plano guardando cambios cada 30 segundos.

### Opción B: desde PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File scripts/auto_backup_to_github.ps1 -IntervalSeconds 30
```

Notas:

- Debes tener sesión activa de Git/GitHub en tu equipo para que `git push` funcione.
- Si hay conflicto remoto, el script avisará para resolver manualmente.

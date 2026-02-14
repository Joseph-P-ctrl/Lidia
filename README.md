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

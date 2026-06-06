# Tarea 12 - App cloud con Supabase + Databricks

## Qué incluye
- Aplicación pública en Streamlit con:
  - Registro / inicio de sesión (Supabase Auth)
  - Inserción de mediciones
  - Panel de análisis con gráficos y tabla
  - Botón de actualización y etiqueta de última actualización
- Job de Databricks para generar datos cada minuto y enviarlos a Supabase

## Cómo ejecutar localmente
1. Crea tu entorno virtual y instala dependencias:
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
2. Copia .env.example a .env y ajusta tus credenciales Supabase.
3. Ejecuta la app:
   streamlit run app.py
4. Ejecuta el job manualmente para probar:
   python databricks_job.py

## Despliegue recomendado
- Streamlit Cloud: conecta este repositorio y apunta a `app.py`.
- Databricks: programa un job con `python databricks_job.py` cada 1 minuto.

## Nota importante
- Si tu proyecto de Supabase requiere verificación de correo, activa el flujo de confirmación en la consola o usa un proveedor de Auth configurado.
